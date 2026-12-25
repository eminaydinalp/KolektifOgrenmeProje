"""SFT ve DPO için ortak parçalar: model yükleme, örnek kodlama, parça parça log-olasılık.

Eğitim örneği değerlendirmeyle birebir aynı biçimdedir:
  istem  = eval_model.build_messages(...) + sohbet şablonu (enable_thinking=True)
           → "...<|im_start|>assistant\n<think>\n" ile biter
  hedef  = modelin o istemden ürettiği metin + "<|im_end|>"
vLLM üretirken de istem token'larının ardına üretilen token'ları ekler, burada da aynısı yapılır.
"""
import json
from pathlib import Path

import torch
from PIL import Image

from eval_model import ROOT, build_messages

MODEL = "Qwen/Qwen3.5-4B"
LORA_TARGETS = (r".*language_model\.layers\.\d+\.(self_attn\.(q|k|v|o)_proj"
                r"|linear_attn\.(in_proj_qkv|in_proj_z|out_proj)|mlp\.(gate|up|down)_proj)")


def load_rows():
    rows = {}
    for l in (ROOT / "data/final/train.jsonl").open(encoding="utf-8"):
        r = json.loads(l)
        rows[r["id"]] = r
    return rows


def load_model(model_name=MODEL):
    from transformers import AutoModelForImageTextToText, AutoProcessor
    processor = AutoProcessor.from_pretrained(model_name)
    model = AutoModelForImageTextToText.from_pretrained(model_name, dtype=torch.bfloat16,
                                                        attn_implementation="sdpa", device_map="cuda")
    model.config.use_cache = False
    return model, processor


def encode_prompt(processor, row):
    """Değerlendirmedekiyle aynı istem: görseller + metin, düşünme açık."""
    msgs = build_messages(row)
    images = []
    for part in msgs[1]["content"]:
        if part["type"] == "image_url":
            path = Path(part["image_url"]["url"].removeprefix("file://"))
            images.append(Image.open(path).convert("RGB"))
            part.clear()
            part["type"] = "image"
    text = processor.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True,
                                         enable_thinking=True)
    enc = processor(text=[text], images=images or None, return_tensors="pt")
    return enc


def encode(processor, row, completion):
    """İstem + hedef. Döner: model girdileri (dict) ve hedefin başladığı konum."""
    enc = encode_prompt(processor, row)
    p_ids = enc["input_ids"][0]
    c_ids = processor.tokenizer(completion + "<|im_end|>", add_special_tokens=False,
                                return_tensors="pt")["input_ids"][0]
    ids = torch.cat([p_ids, c_ids])[None]
    enc = dict(enc)
    enc["input_ids"] = ids
    enc["attention_mask"] = torch.ones_like(ids)
    if "mm_token_type_ids" in enc:
        mm = enc["mm_token_type_ids"]
        enc["mm_token_type_ids"] = torch.cat([mm, torch.zeros((1, len(c_ids)), dtype=mm.dtype)], 1)
    return enc, len(p_ids)


def completion_logps(model, enc, start, chunk=2048):
    """Hedef token'larının log-olasılıkları (tek örnek).

    Kelime dağarcığı çok büyük (248k): tüm logitleri birden hesaplamak ~9 GB tutar.
    Bu yüzden lm_head parça parça uygulanır ve geri yayılımda yeniden hesaplanır.
    """
    dev = model.device
    enc = {k: v.to(dev) for k, v in enc.items()}
    ids = enc["input_ids"][0]
    hidden = model.model(**enc).last_hidden_state[0]
    h = hidden[start - 1:-1]
    target = ids[start:]
    head = model.lm_head

    def piece(hc, tc):
        logits = head(hc).float()
        return torch.gather(torch.log_softmax(logits, -1), 1, tc[:, None])[:, 0]

    out = []
    for i in range(0, len(target), chunk):
        hc, tc = h[i:i + chunk], target[i:i + chunk]
        if torch.is_grad_enabled():
            out.append(torch.utils.checkpoint.checkpoint(piece, hc, tc, use_reentrant=False))
        else:
            out.append(piece(hc, tc))
    return torch.cat(out)

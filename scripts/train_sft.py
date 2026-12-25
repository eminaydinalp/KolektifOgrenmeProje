#!/usr/bin/env python3
"""Qwen3.5-4B üzerinde LoRA SFT (data/sft/sft_train.jsonl, build_sft_data.py üretir).

Tek örneklik adımlar + gradyan biriktirme. Belli aralıklarla doğrulama kaybı (data/sft/sft_val.jsonl,
eğitime girmeyen train soruları) ölçülür, adaptör kaydedilir; en düşük doğrulama kaybı "best" olur.
Test seti (TYT 2023-2026) hiçbir yerde kullanılmaz.

Kullanım:
  python scripts/train_sft.py --run sft_deneme --limit 32 --max-steps 4 --eval-every 2   # duman testi
  python scripts/train_sft.py --run sft
Çıktılar:
  checkpoints/<run>/step_<N>/, checkpoints/<run>/best/   LoRA adaptörleri (git dışı)
  results/<run>/train_log.jsonl, results/<run>/config.json
"""
import argparse
import json
import math
import random
import shutil
import sys
import time
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eval_model import ROOT  # noqa: E402
from train_common import LORA_TARGETS, completion_logps, encode, load_model, load_rows  # noqa: E402


def read(path, limit=None):
    rows = [json.loads(l) for l in (ROOT / path).open(encoding="utf-8")]
    return rows[:limit] if limit else rows


@torch.no_grad()
def val_loss(model, processor, rows, val):
    model.eval()
    tot, n = 0.0, 0
    for ex in val:
        enc, start = encode(processor, rows[ex["id"]], ex["completion"])
        lp = completion_logps(model, enc, start)
        tot += -lp.sum().item()
        n += lp.numel()
    model.train()
    return tot / n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--epochs", type=float, default=2)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--alpha", type=int, default=32)
    ap.add_argument("--dropout", type=float, default=0.05)
    ap.add_argument("--accum", type=int, default=16, help="kaç örnekte bir ağırlık güncellenir")
    ap.add_argument("--warmup", type=int, default=10)
    ap.add_argument("--eval-every", type=int, default=30, help="güncelleme adımı")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--max-steps", type=int, default=None)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--data-dir", default="data/sft", help="sft_train.jsonl ve sft_val.jsonl klasörü (ör. data/sft/expert_turkce)")
    args = ap.parse_args()

    torch.manual_seed(args.seed)
    rows = load_rows()
    train = read(f"{args.data_dir}/sft_train.jsonl", args.limit)
    val = read(f"{args.data_dir}/sft_val.jsonl", 8 if args.limit else None)
    random.Random(args.seed).shuffle(train)

    from peft import LoraConfig, get_peft_model
    model, processor = load_model()
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()
    model = get_peft_model(model, LoraConfig(r=args.rank, lora_alpha=args.alpha, lora_dropout=args.dropout,
                                             target_modules=LORA_TARGETS, task_type="CAUSAL_LM"))
    model.print_trainable_parameters()
    base = model.base_model.model  # Qwen3_5ForConditionalGeneration (LoRA katmanlarıyla)

    total = math.ceil(len(train) * args.epochs / args.accum)
    epoch_end = math.ceil(len(train) / args.accum)
    if args.max_steps:
        total = min(total, args.max_steps)
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=args.lr, weight_decay=0.0)
    sched = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda s: min(1, (s + 1) / args.warmup) * 0.5 * (1 + math.cos(math.pi * min(s, total) / total)))

    ck = ROOT / "checkpoints" / args.run
    res = ROOT / "results" / args.run
    ck.mkdir(parents=True, exist_ok=True)
    res.mkdir(parents=True, exist_ok=True)
    (res / "config.json").write_text(json.dumps(dict(vars(args), train=len(train), val=len(val),
                                                     steps=total), indent=1), encoding="utf-8")
    log = open(res / "train_log.jsonl", "w", encoding="utf-8")

    def evaluate(step):
        v = val_loss(base, processor, rows, val)
        model.save_pretrained(ck / f"step_{step}")
        rec = {"step": step, "val_loss": round(v, 4), "min": round((time.time() - t0) / 60, 1)}
        log.write(json.dumps(rec) + "\n")
        log.flush()
        print("[doğrulama]", rec, flush=True)
        return v

    t0 = time.time()
    best = evaluate(0)
    shutil.copytree(ck / "step_0", ck / "best", dirs_exist_ok=True)
    (ck / "best" / "step.txt").write_text("0")
    step, i, run_loss, run_tok = 0, 0, 0.0, 0
    model.train()
    while step < total:
        group = [train[(i + k) % len(train)] for k in range(args.accum)]
        i += args.accum
        encs = [encode(processor, rows[ex["id"]], ex["completion"]) for ex in group]
        n_tok = sum(e["input_ids"].shape[1] - s for e, s in encs)
        for enc, start in encs:
            lp = completion_logps(base, enc, start)
            loss = -lp.sum() / n_tok  # grup içinde token ortalaması
            loss.backward()
            run_loss += loss.item() * n_tok
            run_tok += lp.numel()
        torch.nn.utils.clip_grad_norm_(params, 1.0)
        opt.step()
        sched.step()
        opt.zero_grad(set_to_none=True)
        step += 1
        if step % 5 == 0 or step == total:
            rec = {"step": step, "train_loss": round(run_loss / run_tok, 4), "lr": sched.get_last_lr()[0],
                   "min": round((time.time() - t0) / 60, 1),
                   "mem_gb": round(torch.cuda.max_memory_allocated() / 2**30, 1)}
            log.write(json.dumps(rec) + "\n")
            log.flush()
            print(f"[adım {step}/{total}]", rec, flush=True)
            run_loss, run_tok = 0.0, 0
        if step % args.eval_every == 0 or step == total or step == epoch_end:  # 1. tur sonu da kaydedilir
            v = evaluate(step)
            if v < best:
                best = v
                shutil.copytree(ck / f"step_{step}", ck / "best", dirs_exist_ok=True)
                (ck / "best" / "step.txt").write_text(str(step))
    print(f"Bitti. En iyi doğrulama kaybı {best:.4f} → {ck / 'best'}")


if __name__ == "__main__":
    main()

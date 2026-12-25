#!/usr/bin/env python3
"""Konu uzmanlarını On-Policy Distillation (OPD) ile tek öğrencide birleştirir.

Her tur:
  1. rollout: güncel öğrenci (birleştirilmiş ağırlıklar, vLLM) turun sorularına kendi cevabını üretir.
     Örnekleme ayarları değerlendirmeyle aynıdır, böylece öğrenci testte göreceği durumlarda eğitilir.
  2. round: her cevabın her token konumunda ters KL hesaplanır ve öğrenci güncellenir:
       L = ortalama_t  KL( p_öğrenci(.|x, y_<t) || p_uzman(konu)(.|x, y_<t) )
     KL tüm kelime dağarcığı üzerinden, sıcaklık 1 ile alınır. Doğru cevap (etiket) kayıpta kullanılmaz.
Öğrenci base modelden başlar. Öğrenci ve 4 uzman aynı base üzerinde LoRA adaptörüdür, yani GPU'da tek model durur.
Üretim ve eğitim 24 GB'a birlikte sığmadığı için ayrı süreçlerdir. Cevaplar tur başındaki öğrenciden gelir.

Eğitim soruları tam modelin ve uzmanların gördüğü sorulardır (data/sft_zor). İzleme eğitime girmeyen
val sorularının sabit bir alt kümesiyle yapılır. Test seti (TYT 2023-2026) hiçbir yerde kullanılmaz.

Kullanım:
  python scripts/train_opd.py run --run opd_duman --limit 192 --round-size 64 --accum 8 --val-n 16   # duman testi
  python scripts/train_opd.py run --run opd
  python scripts/train_opd.py run --run opd_tek --single-teacher sft_zor   # kontrol: öğretmen tam model
Yarıda kalırsa aynı komut kaldığı yerden devam eder. Sonuç: checkpoints/<run>/round_<R>/student
"""
import argparse
import json
import math
import random
import shutil
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eval_model import ROOT, SAMPLING, build_messages, parse_answer  # noqa: E402

TOPICS = ["turkce", "sosyal", "matematik", "fen"]
MODEL = "Qwen/Qwen3.5-4B"


def load_rows():
    return {r["id"]: r for r in map(json.loads, (ROOT / "data/final/train.jsonl").open(encoding="utf-8"))}


def split(args):
    """Döner: turların soru id'leri (liste listesi) ve sabit val id'leri."""
    rows = load_rows()
    val_all = json.loads((ROOT / "data/sft/val_ids.json").read_text(encoding="utf-8"))
    ids = sorted({json.loads(l)["id"] for l in (ROOT / args.data / "sft_train.jsonl").open(encoding="utf-8")})
    test = {json.loads(l)["id"] for l in (ROOT / "data/final/test.jsonl").open(encoding="utf-8")}
    assert not test & (set(ids) | set(val_all)) and not set(ids) & set(val_all), "veri sızıntısı"
    rng = random.Random(args.seed)
    rng.shuffle(ids)
    ids = ids[:args.limit]
    by = defaultdict(list)
    for i in sorted(val_all):
        by[rows[i]["test"]].append(i)
    val = [i for t in TOPICS for i in rng.sample(by[t], min(len(by[t]), args.val_n // len(TOPICS)))]
    return [ids[k:k + args.round_size] for k in range(0, len(ids), args.round_size)], val


# ---------------------------------------------------------------- üretim (vLLM)
def rollout(args):
    from vllm import LLM, SamplingParams
    rows = load_rows()
    rounds, val = split(args)
    r = args.round
    roll_path(args, r).parent.mkdir(parents=True, exist_ok=True)
    todo = [("val", i) for i in val] + ([("train", i) for i in rounds[r]] if r < len(rounds) else [])
    model = MODEL if r == 0 else str(ROOT / "checkpoints" / args.run / "merged")
    llm = LLM(model=model, max_model_len=args.max_tokens + 8192, gpu_memory_utilization=0.90,
              limit_mm_per_prompt={"image": 2}, allowed_local_media_path=str(ROOT),
              seed=args.seed + r, trust_remote_code=True)
    sp = SamplingParams(**SAMPLING["think"], max_tokens=args.max_tokens, seed=args.seed + r)
    outs = llm.chat([build_messages(rows[i]) for _, i in todo], sp,
                    chat_template_kwargs={"enable_thinking": True})
    tmp = roll_path(args, r).with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        for (part, i), o in zip(todo, outs):
            c = o.outputs[0]
            pred = None if c.finish_reason == "length" else parse_answer(c.text)
            f.write(json.dumps({"id": i, "part": part, "test": rows[i]["test"], "prompt_len": len(o.prompt_token_ids),
                                "token_ids": list(c.token_ids), "finish": c.finish_reason, "pred": pred,
                                "correct": pred == rows[i]["answer"], "text": c.text}, ensure_ascii=False) + "\n")
    tmp.rename(roll_path(args, r))


def roll_path(args, r):
    return ROOT / "results" / args.run / f"rollout_{r}.jsonl"


# ---------------------------------------------------------------- eğitim turu
def kl_tokens(model, W, enc, start, teacher, chunk=512, stats=None):
    """Hedef konumlarında KL(öğrenci || uzman). Uzman önce ve gradyansız çalışır, sonra öğrenciye dönülür:
    gradyan checkpointing geri yayılımda ileri geçişi tekrarlar, o sırada öğrenci adaptörü etkin olmalı."""
    import torch
    import torch.nn.functional as F
    from torch.utils.checkpoint import checkpoint
    lm = model.base_model.model
    enc = {k: v.to(lm.device) for k, v in enc.items()}
    grad = torch.is_grad_enabled()
    model.set_adapter(teacher, inference_mode=True)
    with torch.no_grad():
        ht = lm.model(**enc).last_hidden_state[0, start - 1:-1]
    model.set_adapter("student", inference_mode=not grad)
    hs = lm.model(**enc).last_hidden_state[0, start - 1:-1]

    def piece(a, b):
        # float32: bf16 logitlerin yuvarlama hatası küçük KL değerlerini bozar
        s = torch.log_softmax(F.linear(a.float(), W), -1)
        t = torch.log_softmax(F.linear(b.float(), W), -1)
        if stats is not None:
            stats["agree"] += (s.argmax(-1) == t.argmax(-1)).sum().item()
        return (s.exp() * (s - t)).sum(-1)

    out = []
    for i in range(0, len(hs), chunk):
        a, b = hs[i:i + chunk], ht[i:i + chunk]
        out.append(checkpoint(piece, a, b, use_reentrant=False) if grad else piece(a, b))
    return torch.cat(out)


def encode_ids(processor, row, token_ids, prompt_len):
    """İstem + üretilen token'lar (yeniden tokenleştirme yok). İstem uzunluğu vLLM'inkiyle aynı olmalı."""
    import torch
    from train_common import encode_prompt
    enc = dict(encode_prompt(processor, row))
    p = enc["input_ids"][0]
    assert len(p) == prompt_len, f"{row['id']}: istem {len(p)} token, vLLM {prompt_len}"
    enc["input_ids"] = torch.cat([p, torch.tensor(token_ids)])[None]
    enc["attention_mask"] = torch.ones_like(enc["input_ids"])
    if "mm_token_type_ids" in enc:
        mm = enc["mm_token_type_ids"]
        enc["mm_token_type_ids"] = torch.cat([mm, torch.zeros((1, len(token_ids)), dtype=mm.dtype)], 1)
    return enc, len(p)


def train_round(args):
    import torch
    from peft import LoraConfig, PeftModel, get_peft_model
    from train_common import LORA_TARGETS, load_model
    r, t0 = args.round, time.time()
    torch.manual_seed(args.seed + r)
    rows = load_rows()
    rounds, _ = split(args)
    ck, res = ROOT / "checkpoints" / args.run, ROOT / "results" / args.run
    roll = [json.loads(l) for l in roll_path(args, r).open(encoding="utf-8")]
    val, train = [x for x in roll if x["part"] == "val"], [x for x in roll if x["part"] == "train"]

    model, processor = load_model()
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()
    if r == 0:
        model = get_peft_model(model, LoraConfig(r=args.rank, lora_alpha=args.alpha, lora_dropout=0.0,
                                                 target_modules=LORA_TARGETS, task_type="CAUSAL_LM"),
                               adapter_name="student")
    else:
        model = PeftModel.from_pretrained(model, ck / f"round_{r}" / "student", adapter_name="student",
                                          is_trainable=True)
    # öğretmen: konu uzmanı, ya da --single-teacher ile bütün konularda aynı model (kontrol deneyi)
    teacher_of = {t: "tek" if args.single_teacher else t for t in TOPICS}
    for t in sorted(set(teacher_of.values())):
        src = args.single_teacher or f"{args.teachers}_{t}"
        steps = [p for p in (ROOT / "checkpoints" / src).glob("step_*")]
        last = max(steps, key=lambda p: int(p.name.split("_")[1]))  # son kayıt (tam modelle aynı kural)
        model.load_adapter(last, adapter_name=t, is_trainable=False)
        print(f"öğretmen {t}: {last.relative_to(ROOT)}", flush=True)
    for m in model.modules():  # uzman ve öğrenci aynı koşulda karşılaştırılsın
        if isinstance(m, torch.nn.Dropout):
            m.p = 0.0
    model.set_adapter("student")
    W = model.base_model.model.lm_head.weight.detach().float()

    log = open(res / "train_log.jsonl", "a", encoding="utf-8")

    def write(rec):
        rec["min"] = round((time.time() - t0) / 60, 1)
        log.write(json.dumps(rec) + "\n")
        log.flush()
        print(rec, flush=True)

    # --- val: öğrencinin kendi taze cevaplarında uzmana uzaklığı
    model.eval()
    kl, n, st = defaultdict(float), defaultdict(int), {"agree": 0}
    with torch.no_grad():
        for x in val:
            enc, start = encode_ids(processor, rows[x["id"]], x["token_ids"], x["prompt_len"])
            k = kl_tokens(model, W, enc, start, teacher_of[x["test"]], stats=st)
            kl[x["test"]] += k.sum().item()
            n[x["test"]] += len(k)
    N = max(1, sum(n.values()))
    write({"round": r, "val_kl": round(sum(kl.values()) / N, 5), **{f"val_kl_{t}": round(kl[t] / max(1, n[t]), 5) for t in TOPICS},
           "val_top1": round(st["agree"] / N, 4), "val_dogru": f"{sum(x['correct'] for x in val)}/{len(val)}",
           "val_kesilen": sum(x["finish"] == "length" for x in val), "val_tok": N // max(1, len(val))})
    if not train:
        return

    # --- eğitim
    model.train()
    model.set_adapter("student")
    params = [p for name, p in model.named_parameters() if ".student." in name]
    opt = torch.optim.AdamW(params, lr=args.lr, weight_decay=0.0)
    per_round = [math.ceil(len(q) / args.accum) for q in rounds]
    total, step = sum(per_round), sum(per_round[:r])
    if r:
        opt.load_state_dict(torch.load(ck / f"round_{r}" / "opt.pt", map_location="cuda"))

    def lr_at(s):  # train_sft.py ile aynı biçim
        return args.lr * min(1, (s + 1) / args.warmup) * 0.5 * (1 + math.cos(math.pi * s / total))

    torch.cuda.reset_peak_memory_stats()
    for g0 in range(0, len(train), args.accum):
        group = train[g0:g0 + args.accum]
        n_tok = sum(len(x["token_ids"]) for x in group)
        s_kl = 0.0
        for x in group:
            enc, start = encode_ids(processor, rows[x["id"]], x["token_ids"], x["prompt_len"])
            loss = kl_tokens(model, W, enc, start, teacher_of[x["test"]]).sum() / n_tok
            loss.backward()
            s_kl += loss.item()
        gn = torch.nn.utils.clip_grad_norm_(params, 1.0).item()
        for pg in opt.param_groups:
            pg["lr"] = lr_at(step)
        opt.step()
        opt.zero_grad(set_to_none=True)
        step += 1
        write({"round": r, "step": step, "total": total, "train_kl": round(s_kl, 5), "grad_norm": round(gn, 4),
               "lr": lr_at(step - 1), "tok": n_tok, "mem_gb": round(torch.cuda.max_memory_allocated() / 2**30, 1)})
    out = ck / f"round_{r + 1}"
    shutil.rmtree(out, ignore_errors=True)
    model.save_pretrained(out, selected_adapters=["student"])
    torch.save(opt.state_dict(), out / "opt.pt")
    (out / "tamam").write_text(str(step))


# ---------------------------------------------------------------- sürücü
def drive(args, argv):
    ck, res = ROOT / "checkpoints" / args.run, ROOT / "results" / args.run
    ck.mkdir(parents=True, exist_ok=True)
    res.mkdir(parents=True, exist_ok=True)
    rounds, val = split(args)
    cfg = dict(vars(args), rounds=len(rounds), train=sum(map(len, rounds)), val=len(val))
    cfg_file = res / "config.json"
    if cfg_file.exists() and json.loads(cfg_file.read_text(encoding="utf-8")) != cfg:
        raise SystemExit(f"{cfg_file} farklı ayarlarla yazılmış, başka bir --run adı seç")
    cfg_file.write_text(json.dumps(cfg, indent=1), encoding="utf-8")
    me = [sys.executable, str(Path(__file__).resolve())]
    t0 = time.time()

    def sh(cmd):
        subprocess.run(cmd, check=True, cwd=ROOT)

    for r in range(len(rounds) + 1):  # son tur yalnızca val ölçer
        last = r == len(rounds)
        if (ck / f"round_{r + 1}" / "tamam").exists() or (last and (ck / "bitti").exists()):
            continue
        if r and not roll_path(args, r).exists():
            shutil.rmtree(ck / "merged", ignore_errors=True)
            sh([sys.executable, "scripts/merge_lora.py", str(ck / f"round_{r}" / "student"), str(ck / "merged")])
        if not roll_path(args, r).exists():
            sh([*me, "rollout", *argv, "--round", str(r)])
        print(f"[tur {r}/{len(rounds)}] üretim hazır, {(time.time() - t0) / 60:.1f} dk", flush=True)
        sh([*me, "round", *argv, "--round", str(r)])
        print(f"[tur {r}/{len(rounds)}] bitti, {(time.time() - t0) / 60:.1f} dk", flush=True)
    (ck / "bitti").write_text("")
    print("Bitti. Son öğrenci:", ck / "merged")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "rollout", "round"])
    ap.add_argument("--run", required=True)
    ap.add_argument("--teachers", default="sft_zor", help="uzman adaptörleri: checkpoints/<teachers>_<konu>/step_*")
    ap.add_argument("--single-teacher", default=None,
                    help="kontrol deneyi: bütün konularda tek öğretmen, ör. sft_zor (checkpoints/sft_zor/step_*)")
    ap.add_argument("--data", default="data/sft_zor", help="soru listesi buradaki sft_train.jsonl'den alınır")
    ap.add_argument("--round-size", type=int, default=272, help="bir turdaki soru sayısı")
    ap.add_argument("--accum", type=int, default=16)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--warmup", type=int, default=10)
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--alpha", type=int, default=32)
    ap.add_argument("--max-tokens", type=int, default=16384, help="üretim sınırı (eğitim belleği için)")
    ap.add_argument("--val-n", type=int, default=40)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--round", type=int, default=0, help="(iç kullanım)")
    args = ap.parse_args()
    if args.cmd == "run":
        drive(args, sys.argv[2:])
    else:
        {"rollout": rollout, "round": train_round}[args.cmd](args)


if __name__ == "__main__":
    main()

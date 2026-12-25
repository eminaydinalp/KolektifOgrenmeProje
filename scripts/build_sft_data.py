#!/usr/bin/env python3
"""Train sorularında üretilmiş çözümlerden (results/gen_train_think) SFT ve DPO verisi hazırlar.

Yalnızca train seti kullanılır, test (TYT 2023-2026) hiçbir şekilde girmez.

Kurallar:
  - Doğrulama: train sorularının %5'i (soru bazında, seed 0) eğitime girmez, val olarak ayrılır
  - Geçerli doğru çözüm: sınırda kesilmemiş, cevabı doğru şık, sonda açık `answer` satırı var,
    Çince/Kiril/Arap/Japon harfi yok, en fazla --max-tokens token
  - SFT: 4/4 doğru sorudan en kısa 1 çözüm, 1-3/4 doğru sorudan en kısa 2 çözüm
  - DPO: doğru ve yanlış çözümü olan sorularda (en kısa doğru, en kısa yanlış) çiftleri, soru başına en fazla 2,
    iki taraf da en fazla --max-tokens token

Çıktı (data/sft/):
  sft_train.jsonl, sft_val.jsonl   {"id", "completion", "tokens"}
  dpo_train.jsonl, dpo_val.jsonl   {"id", "chosen", "rejected", "chosen_tokens", "rejected_tokens"}
  val_ids.json                     doğrulama sorularının id listesi (eval_model.py --data val)
  stats.json
Kullanım: python scripts/build_sft_data.py
"""
import argparse
import json
import random
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOREIGN = re.compile(r"[Ѐ-ӿ一-鿿؀-ۿ぀-ヿ]")
EXPLICIT = re.compile(r'\banswer"?\s*:\s*"?\**\(?([A-E])\b', re.I)


def clean(o, tok, max_tokens):
    tail = o.split("</think>")[-1]
    return "</think>" in o and tok <= max_tokens and not FOREIGN.search(o) and EXPLICIT.search(tail)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gen", default="results/gen_train_think/predictions.jsonl")
    ap.add_argument("--out", default="data/sft")
    ap.add_argument("--max-tokens", type=int, default=8192)
    ap.add_argument("--val-frac", type=float, default=0.05)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    test_ids = {json.loads(l)["id"] for l in (ROOT / "data/final/test.jsonl").open(encoding="utf-8")}
    gen = [json.loads(l) for l in (ROOT / args.gen).open(encoding="utf-8")]
    assert not test_ids & {g["id"] for g in gen}, "test sorusu üretim verisinde!"

    ids = sorted(g["id"] for g in gen)
    val_ids = set(random.Random(args.seed).sample(ids, round(len(ids) * args.val_frac)))

    out = {k: [] for k in ("sft_train", "sft_val", "dpo_train", "dpo_val")}
    stats = Counter()
    for g in gen:
        sols = list(zip(g["samples"], g["finish"], g["outputs"], g["tokens"]))
        n_correct = sum(s == g["gold"] and f == "stop" for s, f, _, _ in sols)
        good = sorted([(t, o) for s, f, o, t in sols
                       if f == "stop" and s == g["gold"] and clean(o, t, args.max_tokens)])
        wrong = sorted([(t, o) for s, f, o, t in sols
                        if f == "stop" and s is not None and s != g["gold"] and "</think>" in o
                        and t <= args.max_tokens])
        split = "val" if g["id"] in val_ids else "train"
        stats[f"soru_{split}"] += 1
        if not good:
            stats[f"gecerli_cozumu_olmayan_{split}"] += 1
            continue
        k = 1 if n_correct == 4 else 2
        for t, o in good[:k]:
            out[f"sft_{split}"].append({"id": g["id"], "completion": o, "tokens": t})
        # her yanlış çözüm bir doğruyla eşlenir; doğru az ise en kısa doğru tekrar kullanılır
        for i, (tw, ow) in enumerate(wrong[:2]):
            tc, oc = good[min(i, len(good) - 1)]
            out[f"dpo_{split}"].append({"id": g["id"], "chosen": oc, "rejected": ow,
                                        "chosen_tokens": tc, "rejected_tokens": tw})

    d = ROOT / args.out
    d.mkdir(parents=True, exist_ok=True)
    for name, rows in out.items():
        with open(d / f"{name}.jsonl", "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        stats[name] = len(rows)
        stats[f"{name}_soru"] = len({r["id"] for r in rows})
    stats = dict(stats, **{"max_tokens": args.max_tokens, "val_frac": args.val_frac, "seed": args.seed})
    (d / "val_ids.json").write_text(json.dumps(sorted(val_ids), indent=0), encoding="utf-8")
    (d / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

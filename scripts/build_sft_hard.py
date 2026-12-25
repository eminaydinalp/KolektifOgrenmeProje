#!/usr/bin/env python3
"""Zor soru odaklı SFT verisi (öğrenci farkındalıklı seçim).

Aynı öğretmen çözümleri (9B, results/gen_train_9b_merged) ve aynı filtreler (build_sft_data.clean, --max-tokens 24576)
kullanılır. Sadece soru başına kaç çözüm alınacağı öğrencinin (Qwen3.5-4B) o soruyu bilip bilmediğine göre değişir.
Öğrencinin bilgisi Ödev 3'teki 4B üretiminden gelir (her soruda 4 çözüm). Bu üretim eğitime girmez, sadece seçim için okunur.

Kural:
  - 4B 4/4 doğru: en kısa 1 öğretmen çözümü
  - 4B en az bir kez yanlış: tüm temiz doğru öğretmen çözümleri (en fazla 4)
  - 4B üretimi yok (ÖSS): build_sft_data kuralı (öğretmen 4/4 ise 1, değilse 2)

Val soruları data/sft/val_ids.json ile aynıdır ve val verisi data/sft/sft_val.jsonl'den kopyalanır.
Test seti (TYT 2023-2026) hiçbir yerde kullanılmaz.

Çıktı: data/sft_zor/sft_train.jsonl, sft_val.jsonl, stats.json ve data/sft_zor/expert_<konu>/ alt kümeleri
Kullanım: python scripts/build_sft_hard.py
"""
import argparse
import json
import shutil
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_sft_data import ROOT, clean  # noqa: E402

TOPICS = ("turkce", "sosyal", "matematik", "fen")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gen", default="results/gen_train_9b_merged/predictions.jsonl")
    ap.add_argument("--student", default="/home/muhammet/Documents/Projects/-dev3/results/gen_train_think/predictions.jsonl")
    ap.add_argument("--out", default="data/sft_zor")
    ap.add_argument("--max-tokens", type=int, default=24576)
    args = ap.parse_args()

    test_ids = {json.loads(l)["id"] for l in (ROOT / "data/final/test.jsonl").open(encoding="utf-8")}
    train = {json.loads(l)["id"]: json.loads(l) for l in (ROOT / "data/final/train.jsonl").open(encoding="utf-8")}
    gen = [json.loads(l) for l in (ROOT / args.gen).open(encoding="utf-8")]
    student = {}
    for l in Path(args.student).open(encoding="utf-8"):
        r = json.loads(l)
        if r["id"] in train:
            student[r["id"]] = r
    assert not test_ids & ({g["id"] for g in gen} | set(student)), "test sorusu veride!"
    val_ids = set(json.loads((ROOT / "data/sft/val_ids.json").read_text(encoding="utf-8")))

    out, stats = [], Counter()
    for g in gen:
        if g["id"] in val_ids:
            continue
        gold = train[g["id"]]["answer"]
        assert g["gold"] == gold
        sols = list(zip(g["samples"], g["finish"], g["outputs"], g["tokens"]))
        good = sorted([(t, o) for s, f, o, t in sols if f == "stop" and s == gold and clean(o, t, args.max_tokens)])
        if not good:
            continue
        if g["id"] in student:
            assert student[g["id"]]["gold"] == gold
            c4 = sum(s == gold for s in student[g["id"]]["samples"])
            k = 1 if c4 == 4 else 4
            cat = f"4B {c4}/4"
        else:
            n9 = sum(s == gold and f == "stop" for s, f, _, _ in sols)
            k = 1 if n9 == 4 else 2
            cat = "4B yok"
        for t, o in good[:k]:
            out.append({"id": g["id"], "completion": o, "tokens": t})
            stats[cat] += 1

    d = ROOT / args.out
    d.mkdir(parents=True, exist_ok=True)
    with open(d / "sft_train.jsonl", "w", encoding="utf-8") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    shutil.copy(ROOT / "data/sft/sft_val.jsonl", d / "sft_val.jsonl")
    val = [json.loads(l) for l in (d / "sft_val.jsonl").open(encoding="utf-8")]
    for t in TOPICS:
        e = d / f"expert_{t}"
        e.mkdir(exist_ok=True)
        for name, rows in (("sft_train", out), ("sft_val", val)):
            with open(e / f"{name}.jsonl", "w", encoding="utf-8") as f:
                for r in rows:
                    if train[r["id"]]["test"] == t:
                        f.write(json.dumps(r, ensure_ascii=False) + "\n")
    summary = {"sft_train": len(out), "sft_train_soru": len({r["id"] for r in out}), "sft_val": len(val),
               "kategori": dict(sorted(stats.items())),
               "konu": dict(Counter(train[r["id"]]["test"] for r in out)),
               "token_milyon": round(sum(r["tokens"] for r in out) / 1e6, 2), "max_tokens": args.max_tokens}
    (d / "stats.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

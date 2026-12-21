#!/usr/bin/env python3
"""data/processed/*.jsonl dosyalarını train/test setlerine birleştirir.

- test.jsonl  : yalnızca split=test (TYT 2023-2026)
- train.jsonl : split=train ve cevabı + 5 şıkkı olan sorular
- Sızıntı kontrolü: test soru köklerine çok benzeyen eğitim soruları atılır.
- data/final/stats.json : yıl/ders/grup dağılımı
"""
import json
import re
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
FINAL = ROOT / "data" / "final"


def norm(s):
    return re.sub(r"\W+", " ", (s or "").lower()).strip()


def full_text(r):
    """Sızıntı kontrolü için parça + kök + şıklar (genel soru kalıpları tek başına eşleşmesin)."""
    ch = " ".join(r["choices"].get(k, "") for k in "ABCDE")
    return norm(f"{r.get('context') or ''} {r['stem']} {ch}")


def main():
    FINAL.mkdir(parents=True, exist_ok=True)
    recs = []
    for p in sorted(PROC.glob("*.jsonl")):
        recs += [json.loads(l) for l in p.open(encoding="utf-8")]
    test = [r for r in recs if r["split"] == "test"]
    train = [r for r in recs if r["split"] == "train"]

    usable = lambda r: r["answer"] in list("ABCDE") and len(r["choices"]) == 5
    dropped = Counter()
    test_norm = [full_text(r) for r in test if len(full_text(r)) > 60]
    clean = []
    for r in train:
        if not usable(r):
            dropped["eksik_cevap_veya_sik"] += 1
            continue
        n = full_text(r)
        if len(n) > 60 and any(SequenceMatcher(None, n, t).quick_ratio() > 0.85
                               and SequenceMatcher(None, n, t).ratio() > 0.85 for t in test_norm):
            dropped["test_ile_benzer"] += 1
            continue
        clean.append(r)

    for name, rows in (("train", clean), ("test", test)):
        with open(FINAL / f"{name}.jsonl", "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")

    def dist(rows):
        return {
            "toplam": len(rows),
            "yil": dict(sorted(Counter(r["year"] for r in rows).items())),
            "test": dict(Counter(r["test"] for r in rows)),
            "alt_ders": dict(Counter(r["subject"] for r in rows)),
            "grup": dict(Counter(r["group"] for r in rows)),
            "uyarili": sum(1 for r in rows if r["parse_warnings"]),
        }
    stats = {"train": dist(clean), "test": dist(test), "train_atilan": dict(dropped)}
    (FINAL / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

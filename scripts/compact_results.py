"""results/*/predictions.jsonl dosyalarının uzun cevap metni (`outputs`) çıkarılmış kopyasını
results/*/answers.jsonl olarak yazar. GitHub'a yalnızca bu küçük kopyalar gider.
Yeni bir ölçümden sonra: python scripts/compact_results.py"""
import json
from pathlib import Path

for src in sorted((Path(__file__).resolve().parent.parent / "results").glob("*/predictions.jsonl")):
    dst = src.with_name("answers.jsonl")
    n = 0
    with open(src, encoding="utf-8") as f, open(dst, "w", encoding="utf-8") as g:
        for line in f:
            r = json.loads(line)
            r.pop("outputs", None)
            g.write(json.dumps(r, ensure_ascii=False) + "\n")
            n += 1
    print(f"{dst.parent.name}: {n} soru, {dst.stat().st_size // 1024} KB")

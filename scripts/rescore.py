#!/usr/bin/env python3
"""Kayıtlı çıktıları güncel cevap okuma kuralıyla yeniden puanlar (modeli çalıştırmaz).

Kullanım: python scripts/rescore.py base_nothink [başka_run ...]
"""
import json
import sys
from collections import Counter

from eval_model import RESULTS, parse_answer, summarize, to_markdown

for run in sys.argv[1:]:
    d = RESULTS / run
    preds = [json.loads(l) for l in (d / "predictions.jsonl").open(encoding="utf-8")]
    for p in preds:
        old = p["pred"]
        p["samples"] = [None if f == "length" else parse_answer(t) for t, f in zip(p["outputs"], p["finish"])]
        votes = Counter(s for s in p["samples"] if s)
        p["votes"] = dict(votes)
        p["pred"] = votes.most_common(1)[0][0] if votes else None
        p["correct"] = p["pred"] == p["gold"]
        if old != p["pred"]:
            print(f"{p['id']}: {old} -> {p['pred']} (doğru: {p['gold']})")
    (d / "predictions.jsonl").write_text(
        "".join(json.dumps(p, ensure_ascii=False) + "\n" for p in preds), encoding="utf-8")
    meta = json.loads((d / "summary.json").read_text(encoding="utf-8"))["meta"]
    s = summarize(preds)
    (d / "summary.json").write_text(json.dumps({"meta": meta, **s}, ensure_ascii=False, indent=2), encoding="utf-8")
    (d / "summary.md").write_text(to_markdown(s, meta), encoding="utf-8")
    print(run, "genel", s["genel"], "\n", run, "resmi", s["resmi_sorular"])

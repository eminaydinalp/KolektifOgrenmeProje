#!/usr/bin/env python3
"""Qwen3.5-4B (veya eğitilmiş bir checkpoint / öğretmen model) ile TYT 2023-2026 test setini değerlendirir.
--data train ile eğitim sorularına çözüm üretir (SFT verisi). Test seti hiçbir eğitim adımında kullanılmaz.

Her soruya sorunun kırpılmış görüntüsü (+ ortak parça varsa onun görüntüsü) ve çıkarılmış metni
birlikte verilir. Sonuçlar:
  results/<run>/predictions.jsonl  soru bazında ham çıktı, tahmin, doğru/yanlış (ensemble için)
  results/<run>/summary.json       genel / test / alt ders / grup / yıl bazında doğruluk ve ÖSYM neti
  results/<run>/summary.md         aynı tablo, okunur biçimde

Kullanım (Ubuntu, RTX 4090):
  python scripts/eval_model.py --run base_nothink --mode nothink
  python scripts/eval_model.py --run base_think   --mode think
  python scripts/eval_model.py --run deneme --limit 10          # hızlı duman testi
  python scripts/eval_model.py --run base_think_sc5 --mode think --n 5   # 5 örnek + çoğunluk oyu
  python scripts/eval_model.py --dry-run --run kuru             # GPU'suz, rastgele tahminle boru hattı testi
"""
import argparse
import json
import random
import re
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = {"test": ROOT / "data" / "final" / "test.jsonl", "train": ROOT / "data" / "final" / "train.jsonl"}
RESULTS = ROOT / "results"

SYSTEM = ("Sen Türkiye'deki üniversite giriş sınavı (YKS-TYT) sorularını çözen bir öğrencisin. "
          "Sana sorunun görseli ve aynı sorudan otomatik çıkarılmış metin verilir. "
          "Soru ortak bir parçaya bağlıysa o parçanın görseli de ayrıca verilir. "
          "Görseller sorunun tam halidir. Metinde, özellikle formül, tablo ve şekillerde, eksik veya bozuk "
          "yerler olabilir. Böyle durumlarda görseli esas al. Soruyu dikkatlice oku ve doğru seçeneği bul.")
INSTRUCTION = ('Yukarıdaki soruyu çöz. Yanıtının en sonuna seçtiğin şıkkı şu biçimde yaz: '
               '"answer": "X" (X yerine A, B, C, D veya E harfi).')

# Model kartındaki önerilen örnekleme ayarları
SAMPLING = {
    "think": dict(temperature=1.0, top_p=0.95, top_k=20, min_p=0.0, presence_penalty=1.5),
    "nothink": dict(temperature=1.0, top_p=1.0, top_k=40, min_p=0.0, presence_penalty=2.0),
    "greedy": dict(temperature=0.0),
}


def build_text(r, with_text=True):
    parts = []
    if with_text:
        if r.get("context"):
            parts.append("Parça:\n" + r["context"].strip())
        parts.append("Soru:\n" + r["stem"].strip())
        if r.get("choices"):
            parts.append("\n".join(f"{k}) {r['choices'].get(k, '')}" for k in "ABCDE"))
        if r.get("text_incomplete"):
            parts.append("(Not: Bazı formüller/şıklar yalnızca görselde yer alıyor.)")
    else:
        parts.append("Soru görseldedir.")
    parts.append(INSTRUCTION)
    return "\n\n".join(parts)


def build_messages(r, use_image=True, with_text=True):
    content = []
    if use_image:
        for key in ("context_image", "question_image"):
            if r.get(key):
                content.append({"type": "image_url",
                                "image_url": {"url": (ROOT / r[key]).resolve().as_uri()}})
    content.append({"type": "text", "text": build_text(r, with_text)})
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": content}]


# Yalnızca modelin açıkça söylediği cevap kabul edilir; metinden harf tahmini yapılmaz.
ANS_PATTERNS = [
    r'\banswer"?\s*:\s*"?\**\(?([A-E])\b',  # model baştaki tırnağı sık sık atlıyor
    r"\\boxed\{\s*\(?([A-E])\)?\s*\}",
]
_L = r"""[\s:=*"'“”(]*(?-i:([A-E]))(?![\wçğıöşü])(?!\s*(?:,|ve\b|veya\b|değil))"""  # büyük harf, tek şık
# Sonuç cümleleri: yalnızca çıktının son bölümünde aranır
DECLARATIONS = [
    r"\banswer is" + _L,  # model bazen İngilizceye geçiyor
    r"\b(?:cevap|cevabım|cevabımız|yanıt|yanıtım)(?:\s+olan)?(?:\s+(?:şık|seçenek))?" + _L,
    r"\bdoğru\s+(?:şık|seçenek)" + _L,
    r"""(?<![\w])(?-i:([A-E]))[*"'”)]*\s+(?:seçeneğidir|şıkkıdır|(?:şıkkı|seçeneği)\**\s+ile\s+ifade\s+edilir)""",
]


def final_line_answer(text):
    """Son satır tek başına bir şıksa (ör. "C" ya da "E) Cuma") onu döndür."""
    lines = [l.strip().strip("*\"'“” ") for l in text.splitlines() if l.strip()]
    if not lines:
        return None
    m = re.fullmatch(r"([A-E])(?:\)\s*[^→]{0,40})?", lines[-1])
    if not m or (len(lines) > 1 and re.match(r"[A-E]\)", lines[-2])):  # şık listesi tekrarı
        return None
    return m.group(1)


def parse_answer(text):
    """Önce düşünme bölümünden sonrasına bak; açık biçim bulunamazsa sonuç cümlesine."""
    if text is None:
        return None
    tail = text.split("</think>")[-1]
    for scope in (tail, text):
        for pat in ANS_PATTERNS:
            m = re.findall(pat, scope, flags=re.I)
            if m:
                return m[-1].upper()
    if "<think>" in text and "</think>" not in text:
        return None
    end = tail[-400:]
    found = [m for pat in DECLARATIONS for m in re.finditer(pat, end, flags=re.I)]
    if found:
        return max(found, key=lambda m: m.start(1)).group(1)
    return final_line_answer(tail)


def osym_net(rows):
    d = sum(r["correct"] for r in rows)
    y = sum(1 for r in rows if r["pred"] is not None and not r["correct"])
    return round(d - y / 4, 2)


def summarize(preds):
    def block(rows):
        n = len(rows)
        c = sum(r["correct"] for r in rows)
        return {"n": n, "dogru": c, "dogruluk": round(c / n, 4) if n else None,
                "bos/cozumsuz": sum(1 for r in rows if r["pred"] is None), "net": osym_net(rows)}

    out = {"genel": block(preds),
           "resmi_sorular": block([r for r in preds if not r["optional"]])}
    for key in ("year", "test", "subject", "group"):
        g = defaultdict(list)
        for r in preds:
            g[str(r[key])].append(r)
        out[key] = {k: block(v) for k, v in sorted(g.items())}
    # yıl x test (ÖSYM netleri, resmi sorular)
    yt = defaultdict(list)
    for r in preds:
        if not r["optional"]:
            yt[f"{r['year']}/{r['test']}"].append(r)
    out["yil_test_net"] = {k: block(v) for k, v in sorted(yt.items())}
    return out


def to_markdown(s, meta):
    lines = [f"# {meta['run']}", "", "```", json.dumps(meta, ensure_ascii=False, indent=1), "```", ""]
    def table(title, d):
        lines.extend([f"## {title}", "", "| | n | doğru | doğruluk | net | cevapsız |", "|---|---|---|---|---|---|"])
        for k, v in d.items():
            lines.append(f"| {k} | {v['n']} | {v['dogru']} | {v['dogruluk']:.1%} | {v['net']} | {v['bos/cozumsuz']} |")
        lines.append("")
    table("Genel", {"tüm sorular": s["genel"], f"resmi {s['resmi_sorular']['n']} (seçmeli hariç)": s["resmi_sorular"]})
    table("Yıl", s["year"])
    table("Test", s["test"])
    table("Alt ders", s["subject"])
    table("Görsel grubu", s["group"])
    table("Yıl / test (resmi sorular)", s["yil_test_net"])
    return "\n".join(lines)


def run_vllm(chunks, args):
    """Parça parça üretir (her parça bitince diske yazılır, çökmede kayıp olmaz)."""
    from vllm import LLM, SamplingParams

    llm = LLM(model=args.model, max_model_len=args.max_model_len,
              gpu_memory_utilization=args.gpu_mem, limit_mm_per_prompt={"image": 2},
              allowed_local_media_path=str(ROOT), seed=args.seed, trust_remote_code=True,
              quantization=args.quantization)
    sp = dict(SAMPLING["greedy" if args.greedy else args.mode])
    sp.update(max_tokens=args.max_tokens, n=args.n, seed=args.seed)
    params = SamplingParams(**sp)
    for rows in chunks:
        convs = [build_messages(r, not args.no_image, not args.no_text) for r in rows]
        outs = llm.chat(convs, params, chat_template_kwargs={"enable_thinking": args.mode == "think"})
        yield rows, [[(o.text, len(o.token_ids), o.finish_reason) for o in out.outputs] for out in outs]


def run_dry(chunks, args):
    rng = random.Random(args.seed)
    for rows in chunks:
        yield rows, [[(f'... "answer": "{rng.choice("ABCDE")}"', 5, "stop") for _ in range(args.n)] for _ in rows]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, help="sonuç klasörü adı")
    ap.add_argument("--model", default="Qwen/Qwen3.5-4B", help="HF adı veya yerel checkpoint yolu")
    ap.add_argument("--mode", choices=["think", "nothink"], default="nothink")
    ap.add_argument("--greedy", action="store_true", help="temperature=0 (tekrarlanabilir)")
    ap.add_argument("--n", type=int, default=1, help="soru başına örnek sayısı (çoğunluk oyu)")
    ap.add_argument("--max-tokens", type=int, default=None)
    ap.add_argument("--max-model-len", type=int, default=40960)
    ap.add_argument("--gpu-mem", type=float, default=0.90)
    ap.add_argument("--quantization", default=None, help="ör. fp8 (9B öğretmeni 24 GB'a sığdırmak için)")
    ap.add_argument("--no-image", action="store_true", help="görsel verme (ablasyon)")
    ap.add_argument("--no-text", action="store_true", help="yalnızca görsel ver (ablasyon)")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--years", nargs="*", type=int, default=None, help="ör. --years 2025")
    ap.add_argument("--ids-file", default=None, help="yalnızca bu JSON listesindeki soru id'leri (ör. yeniden üretim)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--data", choices=["test", "train", "val"], default="test",
                    help="train: eğitim verisi üretimi; val: eğitime girmeyen doğrulama soruları (test kullanılmaz)")
    ap.add_argument("--resume", action="store_true", help="yarım kalan çalıştırmaya devam et")
    ap.add_argument("--chunk", type=int, default=200, help="kaç soruda bir diske yazılsın")
    args = ap.parse_args()
    if args.max_tokens is None:
        args.max_tokens = 32768 if args.mode == "think" else 8192

    rows = [json.loads(l) for l in DATA["train" if args.data == "val" else args.data].open(encoding="utf-8")]
    if args.data == "val":
        val_ids = set(json.loads((ROOT / "data" / "sft" / "val_ids.json").read_text(encoding="utf-8")))
        rows = [r for r in rows if r["id"] in val_ids]
    if args.years:
        rows = [r for r in rows if r["year"] in args.years]
    if args.ids_file:
        ids = set(json.loads(Path(args.ids_file).read_text(encoding="utf-8")))
        rows = [r for r in rows if r["id"] in ids]
    if args.limit:
        rows = random.Random(args.seed).sample(rows, min(args.limit, len(rows)))
    if not args.no_image:
        missing = [r["question_image"] for r in rows if not (ROOT / r["question_image"]).exists()]
        if missing:
            raise SystemExit(f"{len(missing)} görsel yok (ör. {missing[0]}). Önce: python scripts/extract_questions.py")

    out_dir = RESULTS / args.run
    out_dir.mkdir(parents=True, exist_ok=True)
    pred_file = out_dir / "predictions.jsonl"
    preds = []
    if args.resume and pred_file.exists():
        preds = [json.loads(l) for l in pred_file.open(encoding="utf-8")]
        done = {p["id"] for p in preds}
        rows_todo = [r for r in rows if r["id"] not in done]
        print(f"Devam: {len(done)} soru hazır, {len(rows_todo)} kaldı")
    else:
        pred_file.write_text("", encoding="utf-8")
        rows_todo = rows
    chunks = [rows_todo[i:i + args.chunk] for i in range(0, len(rows_todo), args.chunk)]

    t0 = time.time()
    for k, (part, gens) in enumerate((run_dry if args.dry_run else run_vllm)(chunks, args), 1):
        with open(pred_file, "a", encoding="utf-8") as f:
            for r, g in zip(part, gens):
                # sınırda kesilen çıktı cevapsız sayılır (metinden rastgele harf alınmasın)
                samples = [None if fr == "length" else parse_answer(t) for t, _, fr in g]
                votes = Counter(s for s in samples if s)
                pred = votes.most_common(1)[0][0] if votes else None
                rec = {"id": r["id"], "year": r["year"], "test": r["test"], "subject": r["subject"],
                       "group": r["group"], "optional": r["optional"], "gold": r["answer"],
                       "pred": pred, "correct": pred == r["answer"], "samples": samples,
                       "votes": dict(votes), "tokens": [n for _, n, _ in g],
                       "finish": [fr for _, _, fr in g], "outputs": [t for t, _, _ in g]}
                preds.append(rec)
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"[parça {k}/{len(chunks)}] {len(preds)}/{len(rows)} soru | {(time.time() - t0) / 60:.1f} dk", flush=True)
    elapsed = time.time() - t0

    meta = {"run": args.run, "data": args.data, "model": args.model, "mode": args.mode, "greedy": args.greedy, "n": args.n,
            "quantization": args.quantization, "image": not args.no_image, "text": not args.no_text, "max_tokens": args.max_tokens,
            "questions": len(rows), "seconds": round(elapsed),
            "truncated": sum(1 for p in preds for fr in p["finish"] if fr == "length")}
    s = summarize(preds)
    (out_dir / "summary.json").write_text(json.dumps({"meta": meta, **s}, ensure_ascii=False, indent=2),
                                          encoding="utf-8")
    md = to_markdown(s, meta)
    (out_dir / "summary.md").write_text(md, encoding="utf-8")
    g, o = s["genel"], s["resmi_sorular"]
    print(f"\n{args.run}: doğruluk {g['dogruluk']:.1%} ({g['dogru']}/{g['n']}), "
          f"resmi sorularda net {o['net']} | {elapsed/60:.1f} dk | kesilen çıktı: {meta['truncated']}")
    print(f"Ayrıntı: {out_dir/'summary.md'}")


if __name__ == "__main__":
    main()

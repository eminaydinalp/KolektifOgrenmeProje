#!/usr/bin/env python3
"""ÖSYM TYT/YGS/ÖSS kitapçık PDF'lerinden soru kayıtları çıkarır.

Çıktı: data/processed/<id>.jsonl  ve  data/images/<id>/<test>_<no>.png

Her kayıt:
  id, exam, year, split, test (turkce/sosyal/matematik/fen), subject (alt ders),
  number, stem (soru kökü), choices {A..E}, answer, group, has_figure,
  question_image (sorunun tamamının kırpılmış görüntüsü),
  optional (TYT sosyal 21-25 gibi seçmeli sorular), page, bbox, parse_warnings

group etiketi (sezgisel, scripts/review_groups.py ile gözden geçirilebilir):
  text_only       : bölgede şekil/çizim yok
  convertible     : yalnızca küçük vektör çizimler (kesir çizgisi, alt çizgi, basit tablo)
  image_required  : raster görsel ya da büyük çizim (grafik, geometri, harita, deney düzeneği)

Kullanım:
  python scripts/extract_questions.py                 # data/raw içindeki her şey
  python scripts/extract_questions.py --only tyt_2025
"""
import argparse
import json
import re
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
IMG = ROOT / "data" / "images"
SOURCES = ROOT / "data" / "sources.json"

TESTS = ["turkce", "sosyal", "matematik", "fen"]
TEST_TITLE = [
    ("turkce", re.compile(r"TÜRKÇE\s+TEST", re.I)),
    ("sosyal", re.compile(r"SOSYAL\s+B[İI]L[İI]MLER\s+TEST", re.I)),
    ("matematik", re.compile(r"MATEMAT[İI]K\s+TEST", re.I)),
    ("fen", re.compile(r"FEN\s+B[İI]L[İI]MLER[İI]\s+TEST", re.I)),
]
KEY_TITLE = [
    ("turkce", re.compile(r"^TÜRKÇE", re.I)),
    ("sosyal", re.compile(r"^SOSYAL", re.I)),
    ("matematik", re.compile(r"MATEMAT[İI]K", re.I)),
    ("fen", re.compile(r"^FEN", re.I)),
]
NUM = re.compile(r"^(\d{1,2})\.$")
CHOICE = re.compile(r"^([A-E])\)(.*)$")
INSTR = re.compile(r"^(Bu testte|Cevaplarınızı)", re.I)
PASSAGE = re.compile(r"(\d{1,2})\s*\.?\s*[-–]\s*(\d{1,2})\s*\.\s*soruları", re.I)
RANGE = re.compile(r"([A-ZÇĞİÖŞÜ][A-Za-zÇĞİÖŞÜçğıöşüâ ]+?)\s*\(\s*(\d+)\s*[-–—]\s*(\d+)\s*\)")
DEFAULT_SUBJECTS = {
    "TYT": {
        "turkce": [("Türkçe", 1, 40)],
        "sosyal": [("Tarih", 1, 5), ("Coğrafya", 6, 10), ("Felsefe", 11, 15),
                   ("Din Kültürü ve Ahlak Bilgisi", 16, 20)],
        "matematik": [("Temel Matematik", 1, 40)],
        "fen": [("Fizik", 1, 7), ("Kimya", 8, 14), ("Biyoloji", 15, 20)],
    },
    "YGS": {  # 2012 kitapçığında aralık yazmıyor; 2010-2011 kitapçıklarındaki düzen kullanılır
        "turkce": [("Türkçe", 1, 40)],
        "sosyal": [("Tarih", 1, 17), ("Coğrafya", 18, 31), ("Felsefe", 32, 40)],
        "matematik": [("Temel Matematik", 1, 40)],
        "fen": [("Fizik", 1, 14), ("Kimya", 15, 27), ("Biyoloji", 28, 40)],
    },
    "ÖSS": {  # 2006-2009 1. bölüm, her test 30 soru. Sosyal/Fen aralıkları kitapçık başlığından okunur
        "turkce": [("Türkçe", 1, 30)],
        "sosyal": [("Tarih", 1, 13), ("Coğrafya", 14, 23), ("Felsefe", 24, 30)],
        "matematik": [("Temel Matematik", 1, 30)],
        "fen": [("Fizik", 1, 13), ("Kimya", 14, 22), ("Biyoloji", 23, 30)],
    },
}


# ----------------------------------------------------------------- cevap anahtarı
def is_key_page(page):
    return len(re.findall(r"\b\d{1,2}\.\s*[A-E]\b", page.get_text())) >= 20


def parse_answer_key(doc):
    """Konuma dayalı: 'N.' kelimesinin sağındaki A-E harfini eşle.
    Test sırası: başlıkların x/y konumuna göre ya da numaranın 1'e dönmesine göre."""
    pages = [p for p in doc if is_key_page(p)]
    seqs = []
    for page in pages:
        words = page.get_text("words")
        nums = [w for w in words if re.fullmatch(r"\d{1,2}\.", w[4])]
        lets = [w for w in words if re.fullmatch(r"[A-E]", w[4].strip())]
        pairs = []
        for n in nums:
            cy = (n[1] + n[3]) / 2
            c = [l for l in lets if abs((l[1] + l[3]) / 2 - cy) < 6 and 0 <= l[0] - n[2] < 60]
            if c:
                l = min(c, key=lambda l: l[0] - n[2])
                pairs.append((n[0], n[1], int(n[4][:-1]), l[4].strip()))
        # sütunlara ayır (x kümeleri)
        pairs.sort(key=lambda p: p[0])
        cols, cur = [], []
        for p in pairs:
            if cur and p[0] - cur[-1][0] > 20:
                cols.append(cur)
                cur = []
            cur.append(p)
        if cur:
            cols.append(cur)
        for c in cols:
            seqs.extend(sorted(c, key=lambda p: p[1]))
    keys, cur, prev = [], {}, 0
    for p in seqs:
        if p[2] <= prev and cur:
            keys.append(cur)
            cur = {}
        cur[p[2]] = p[3]
        prev = p[2]
    if cur:
        keys.append(cur)
    # sütun bölünmüş testleri birleştir (ör. 1-20 | 21-40): devam eden numaralar
    merged = []
    for k in keys:
        if merged and min(k) == max(merged[-1]) + 1:
            merged[-1].update(k)
        else:
            merged.append(k)
    return {TESTS[i]: k for i, k in enumerate(merged[:4])}


# ----------------------------------------------------------------- sayfa analizi
def content_bounds(page, words):
    H = page.rect.height
    top = 0.085 * H
    instr = [w for w in words if w[1] < 0.3 * H and re.search(r"işaretleyiniz", w[4])]
    if instr:
        top = max(w[3] for w in instr) + 3
    bottom = 0.875 * H
    W = page.rect.width
    # sayfa altlığı: "Diğer sayfaya geçiniz." ya da ortadaki sayfa numarası.
    # Formüllerdeki tek başına sayılar (üs, alt indis) sayfa numarası sanılmasın diye
    # sayı için sayfanın en altında (TYT/YGS %87-91, ÖSS %93-95) ve yatayda ortada olma şartı aranır
    # (ÖSS'de soruların alt kısmı kesiliyordu).
    low = [w for w in words if w[1] > 0.8 * H and (
        w[4].startswith("Diğer")
        or (re.fullmatch(r"\d{1,2}", w[4]) and w[1] > 0.865 * H
            and 0.45 * W < (w[0] + w[2]) / 2 < 0.55 * W))]
    if low:
        bottom = min(w[1] for w in low) - 2
    return top, bottom


# Symbol yazı tipiyle dizilmiş karakterler PDF'ten özel kullanım alanı (U+F0xx) olarak çıkıyor
SYMBOL = str.maketrans({
    "\uf020": " ", "\uf028": "(", "\uf029": ")", "\uf02a": "", "\uf02b": "+", "\uf02d": "−",
    "\uf03c": "<", "\uf03d": "=", "\uf070": "π", "\uf0a3": "≤", "\uf0b0": "°", "\uf0b7": "•",
})
UNREADABLE = re.compile(r"[\x80-\x9f]")  # bozuk kodlamalı formül yazı tipi


def clean_text(s):
    return UNREADABLE.sub("", s.translate(SYMBOL))


def lines_text(words):
    """Kelimeleri satırlara toplayıp metin üret."""
    if not words:
        return ""
    ws = sorted(words, key=lambda w: ((w[1] + w[3]) / 2, w[0]))
    lines, cur, cy = [], [], None
    for w in ws:
        y = (w[1] + w[3]) / 2
        if cy is not None and abs(y - cy) > 4:
            lines.append(cur)
            cur = []
        cur.append(w)
        cy = y if len(cur) == 1 else cy
    lines.append(cur)
    return clean_text("\n".join(" ".join(w[4] for w in sorted(l, key=lambda w: w[0])) for l in lines))


def _rkey(r):
    return tuple(int(round(v / 3)) for v in r)


def layout_keys(doc):
    """Birçok sayfada aynı yerde tekrar eden çizim/görseller = sayfa düzeni veya filigran."""
    from collections import Counter
    cnt = Counter()
    for page in doc:
        ks = {("d",) + _rkey(d["rect"]) for d in page.get_drawings()}
        ks |= {("i", info.get("xref", 0)) for info in page.get_image_info(xrefs=True)}
        ks |= {("ib",) + _rkey(pymupdf.Rect(info["bbox"])) for info in page.get_image_info()}
        cnt.update(ks)
    th = max(3, int(0.25 * len(doc)))
    return {k for k, v in cnt.items() if v >= th}


def classify(page, rect, layout=frozenset()):
    """Dönüş: (grup, büyük şekil kutuları, satır içi küçük görseller [formül/şık görselleri])."""
    figs, inline = [], []
    for info in page.get_image_info(xrefs=True):
        br = pymupdf.Rect(info["bbox"])
        if ("i", info.get("xref", 0)) in layout and info.get("xref", 0):
            continue
        if ("ib",) + _rkey(br) in layout:
            continue
        r = br & rect
        if r.width > 15 and r.height > 25:
            figs.append(r)
        elif r.width > 3 and r.height > 3:
            inline.append(r)
    small = 0
    for d in page.get_drawings():
        r = d["rect"]
        if not r.intersects(rect) or ("d",) + _rkey(r) in layout:
            continue
        r = r & rect
        if r.width > 35 and r.height > 25:
            figs.append(r)
        elif r.width > 1.5 or r.height > 1.5:
            small += 1
    # iç içe/küçük kutuları birleştir
    merged = []
    for f in sorted(figs, key=lambda r: -r.get_area()):
        if any((f & m).get_area() > 0.6 * f.get_area() for m in merged):
            continue
        merged.append(pymupdf.Rect(f))
    if merged:
        return "image_required", merged, inline
    if small >= 2 or inline:
        return "convertible", [], inline
    return "text_only", [], inline


def split_question(words, x_choice_min):
    """Bölgedeki kelimeleri kök + şıklara ayır."""
    # aynı satırdaki şıklar birkaç piksel farklı y'de olabilir: önce satırlara topla, sonra x'e göre sırala
    markers = sorted([w for w in words if CHOICE.match(w[4])], key=lambda w: w[1])
    line, start = 0, None
    keyed = []
    for w in markers:
        if start is not None and w[1] - start > 4:
            line += 1
            start = w[1]
        if start is None:
            start = w[1]
        keyed.append(((line, w[0]), w))
    markers = [w for _, w in sorted(keyed, key=lambda k: k[0])]
    # son tam A..E dizisini seç
    seq = None
    for i in range(len(markers) - 4, -1, -1):
        cand = markers[i:i + 5]
        if [CHOICE.match(w[4]).group(1) for w in cand] == list("ABCDE"):
            seq = cand
            break
    if not seq:
        return lines_text(words), {}, False
    a_y = seq[0][1]
    stem_w, ch_w = [], {k: [] for k in "ABCDE"}
    for w in words:
        if w in seq:
            rest = CHOICE.match(w[4]).group(2)
            if rest:
                ch_w[w[4][0]].append((w[0] + 10, w[1], w[2], w[3], rest))
            continue
        cy = (w[1] + w[3]) / 2
        if cy < a_y - 2:
            stem_w.append(w)
            continue
        cands = [m for m in seq if m[1] - 3 <= cy and m[0] <= w[0] + 2]
        if not cands:
            stem_w.append(w)
            continue
        m = max(cands, key=lambda m: (m[1] // 4, m[0]))
        ch_w[m[4][0]].append(w)
    choices = {k: lines_text(v).replace("\n", " ").strip() for k, v in ch_w.items()}
    return lines_text(stem_w), choices, True


def subject_ranges(text):
    out = []
    for m in RANGE.finditer(text):
        name = re.sub(r"\s+", " ", m.group(1)).strip()
        name = re.sub(r"^(Bu testte )?(sırasıyla,?\s*)", "", name, flags=re.I).strip(" ,")
        if re.search(r"için\s+Felsefe$", name):
            name = "Felsefe (Din Kültürü yerine seçmeli)"
        out.append((name, int(m.group(2)), int(m.group(3))))
    return out


def extract(ex, pdf_paths):
    exam = ex["exam"]
    img_dir = IMG / ex["id"]
    img_dir.mkdir(parents=True, exist_ok=True)
    records, key = [], {}

    for part, pdf in pdf_paths:
        doc = pymupdf.open(pdf)
        layout = layout_keys(doc)
        k = parse_answer_key(doc)
        for t, v in k.items():
            key.setdefault(t, v)
        if part == "answer_key":
            continue
        test = part if part in TESTS else None
        expected = 1
        ranges = {}
        found = []  # (test, num, page, col, y0, x0num)
        passages = []
        for pno, page in enumerate(doc):
            if is_key_page(page):
                continue
            W, H = page.rect.width, page.rect.height
            words = [w for w in page.get_text("words") if (w[3] - w[1]) < 16]
            head = " ".join(w[4] for w in words if w[1] < 0.1 * H)
            for t, rx in TEST_TITLE:
                if rx.search(head) and t != test:
                    test, expected = t, 1
                    break
            if test is None:
                continue
            if test not in ranges:
                r = subject_ranges(" ".join(w[4] for w in words if w[1] < 0.3 * H))
                if r:
                    ranges[test] = r
            top, bottom = content_bounds(page, words)
            # soru numaraları
            linewords = {}
            for w in words:
                linewords.setdefault((round((w[1] + w[3]) / 2 / 3)), []).append(w)
            cands = []
            for w in words:
                m = NUM.match(w[4])
                if not m or w[1] < top - 1 or w[1] > bottom:
                    continue
                xr = w[0] / W
                col = 0 if 0.04 < xr < 0.14 else (1 if 0.48 < xr < 0.57 else None)
                if col is None:
                    continue
                nxt = sorted([v for v in words if abs((v[1] + v[3]) / 2 - (w[1] + w[3]) / 2) < 3
                              and 0 < v[0] - w[2] < 80], key=lambda v: v[0])[:2]
                if nxt and INSTR.match(" ".join(v[4] for v in nxt)):
                    continue
                if nxt and re.fullmatch(r"[-–—](\d{1,2}\.?)?", nxt[0][4]):
                    continue  # "35. - 36. soruları ..." başlığı ("----." ile başlayan soru değil)
                if any(NUM.match(v[4]) and abs((v[1] + v[3]) / 2 - (w[1] + w[3]) / 2) < 3
                       and 0 < w[0] - v[2] < 30 for v in words):
                    continue  # "15. 18. yüzyılda ..." içindeki ikinci sayı soru numarası değil
                cands.append((col, w[1], int(m.group(1)), w))
            cands.sort(key=lambda c: (c[0], c[1]))
            page_q = []
            for col, y, n, w in cands:
                if expected <= n <= expected + 2:
                    if n != expected:
                        print(f"  [uyarı] {ex['id']} {test}: {expected} atlandı (s.{pno+1})")
                    page_q.append([test, n, pno, col, y, w[0]])
                    expected = n + 1
            # ortak parça başlıkları: "35 - 36. soruları aşağıdaki parçaya göre cevaplayınız."
            heads = []
            for w in words:
                if not w[4].startswith("soruları") or w[1] < top - 12:
                    continue
                col = 0 if w[0] < W / 2 else 1
                same = sorted([v for v in words if abs((v[1] + v[3]) / 2 - (w[1] + w[3]) / 2) < 3
                               and (0 if v[0] < W / 2 else 1) == col], key=lambda v: v[0])
                m = PASSAGE.search(" ".join(v[4] for v in same))
                if m:
                    heads.append((col, w[1], int(m.group(1)), int(m.group(2)), max(v[3] for v in same)))
            for col, hy, a, b, hy1 in heads:
                if True:
                    nq = min([o[4] for o in page_q if o[3] == col and o[4] > hy] + [bottom + 3])
                    x0 = 0.06 * W if col == 0 else W / 2 + 0.03 * W
                    x1 = W / 2 - 4 if col == 0 else W - 0.04 * W
                    prect = pymupdf.Rect(x0, hy1 + 1, x1, nq - 3)
                    ptxt = lines_text([v for v in words if prect.contains(
                        pymupdf.Point((v[0] + v[2]) / 2, (v[1] + v[3]) / 2))])
                    ptxt = re.sub(r"^\s*cevaplayınız\.?\s*", "", ptxt)
                    if "cevaplayacaktır" in ptxt:
                        continue  # seçmeli soru talimatı (başlık yine önceki sorunun alt sınırını belirler)
                    passages.append({"test": test, "a": a, "b": b, "text": ptxt,
                                     "rect": prect, "page": page, "pno": pno})
            for i, q in enumerate(page_q):
                nxt = next((o for o in page_q[i + 1:] if o[3] == q[3]), None)
                y1 = nxt[4] - 3 if nxt else bottom
                for col, hy, a, b, hy1 in heads:
                    if col == q[3] and q[4] + 5 < hy < y1:
                        y1 = hy - 3
                for w in words:  # "... TESTİ BİTTİ." altlığı soruya dahil edilmez
                    if w[4].startswith("BİTTİ") and (0 if w[0] < W / 2 else 1) == q[3] and q[4] < w[1] < y1:
                        y1 = w[1] - 3
                x0 = q[5] - 3
                x1 = W / 2 - 4 if q[3] == 0 else W - 0.04 * W
                rect = pymupdf.Rect(x0, q[4] - 3, x1, y1)
                rw = [w for w in words
                      if rect.contains(pymupdf.Point((w[0] + w[2]) / 2, (w[1] + w[3]) / 2))
                      and not (w[1] == q[4] and NUM.match(w[4]) and abs(w[0] - q[5]) < 1)]
                found.append((q, rect, rw, page))

        for q, rect, rw, page in found:
            t, n = q[0], q[1]
            stem, choices, ok = split_question(rw, rect.x0)
            group, figs, inline = classify(page, rect, layout)
            choice_imgs = {}
            markers = [w for w in rw if CHOICE.match(w[4])]
            for L, v in list(choices.items()):
                if v:
                    continue
                mk = [w for w in markers if w[4].startswith(L + ")")]
                if not mk:
                    continue
                m = mk[-1]
                cands = [r for r in inline + figs if abs((r.y0 + r.y1) / 2 - (m[1] + m[3]) / 2) < 12 and r.x0 >= m[2] - 2]
                if cands:
                    choice_imgs[L] = min(cands, key=lambda r: r.x0)
            # kırpmayı içeriğe daralt (alttaki boşluk)
            if rw:
                # küçük vektör parçaları (ör. çizgilerle çizilmiş tablo); sayfa düzeni ve uzun çizgiler hariç
                strokes = [d["rect"].y1 for d in page.get_drawings()
                           if ("d",) + _rkey(d["rect"]) not in layout
                           and d["rect"].height < 60 and d["rect"].width < 0.4 * page.rect.width
                           and d["rect"].x0 >= rect.x0 and d["rect"].x1 <= rect.x1
                           and rect.y0 <= d["rect"].y0 and d["rect"].y1 <= rect.y1]
                ymax = max([w[3] for w in rw] + [f.y1 for f in figs + inline] + strokes)
                rect = pymupdf.Rect(rect.x0, rect.y0, rect.x1, min(rect.y1, ymax + 6))
            warn = [] if ok else ["choices_not_found"]
            if ok and any(not v and k not in choice_imgs for k, v in choices.items()):
                if group != "image_required":
                    warn.append("empty_choice")
            text_incomplete = bool(inline) or bool(choice_imgs) or any(UNREADABLE.search(w[4]) for w in rw)
            subj, optional = None, False
            rr = ranges.get(t) or DEFAULT_SUBJECTS.get(exam, {}).get(t, [])
            for name, a, b in rr:
                if a <= n <= b:
                    subj = name
            if t == "sosyal" and n > (20 if exam == "TYT" else 40):
                optional = True
            stem_id = f"{t}_{n:02d}"
            ctx, ctx_img = None, None
            for ps in passages:
                if ps["test"] == t and ps["a"] <= n <= ps["b"]:
                    ctx = ps["text"]
                    cp = img_dir / f"{t}_{ps['a']:02d}-{ps['b']:02d}_parca.png"
                    if not cp.exists():
                        ps["page"].get_pixmap(clip=ps["rect"], dpi=200).save(cp)
                    ctx_img = str(cp.relative_to(ROOT))
            qimg = img_dir / f"{stem_id}.png"
            page.get_pixmap(clip=rect, dpi=200).save(qimg)
            records.append({
                "id": f"{ex['id']}_{stem_id}", "exam": exam, "year": ex["year"], "split": ex["split"],
                "test": t, "subject": subj, "number": n, "optional": optional,
                "context": ctx, "context_image": ctx_img,
                "stem": stem, "choices": choices, "answer": None,
                "text_incomplete": text_incomplete,
                "group": group, "has_figure": group == "image_required",
                "question_image": str(qimg.relative_to(ROOT)),
                "page": page.number + 1, "bbox": [round(v, 1) for v in rect],
                "source_pdf": Path(pdf).name, "parse_warnings": warn,
            })

    for r in records:
        r["answer"] = key.get(r["test"], {}).get(r["number"])
        if r["answer"] is None:
            r["parse_warnings"].append("answer_missing")
    return records


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*")
    args = ap.parse_args()
    src = json.loads(SOURCES.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    order = ["booklet"] + TESTS + ["answer_key"]
    for ex in src["exams"]:
        if args.only and ex["id"] not in args.only:
            continue
        paths = [(p, RAW / f"{ex['id']}__{p}.pdf") for p in sorted(ex["files"], key=order.index)]
        paths = [(p, f) for p, f in paths if f.exists()]
        if not paths:
            print(f"[yok]  {ex['id']} (önce download_pdfs.py)")
            continue
        recs = extract(ex, paths)
        with open(OUT / f"{ex['id']}.jsonl", "w", encoding="utf-8") as f:
            for r in recs:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        by_test = {t: sum(1 for r in recs if r["test"] == t) for t in TESTS}
        warn = sum(1 for r in recs if r["parse_warnings"])
        groups = {g: sum(1 for r in recs if r["group"] == g)
                  for g in ("text_only", "convertible", "image_required")}
        print(f"[ok]   {ex['id']}: {len(recs)} soru {by_test} | uyarılı: {warn} | {groups}")


if __name__ == "__main__":
    main()

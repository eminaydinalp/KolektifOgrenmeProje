#!/usr/bin/env python3
"""Claude Code oturumlarını zaman damgalı tek bir PDF'e çevirir (YZ kullanım raporu teslimi).

export_claude_sessions.py ile aynı kayıtları ve aynı kuralları kullanır. HTML üretir, Chrome ile PDF'e basar.
Kullanım: .venv/bin/python scripts/export_sessions_pdf.py     (gerekli paket: markdown)
"""
import argparse
import html
import json
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

import markdown

sys.path.insert(0, str(Path(__file__).resolve().parent))
from export_claude_sessions import OUT, ROOT, role_of, ts  # noqa: E402

MAX_TOOL = 1500
CLS = {"Kullanıcı": "u", "Claude": "c", "Araç sonucu": "t", "Sistem (otomatik)": "s"}
CSS = """
@page{size:A4;margin:16mm 14mm 16mm 14mm;@bottom-center{content:counter(page) " / " counter(pages);font:8pt sans-serif;color:#666}}
body{font:9.5pt/1.42 "DejaVu Sans","Noto Sans",sans-serif;color:#191919;margin:0}
h1{font-size:17pt;margin:0 0 8pt}.body h1,.body h2,.body h3,.body h4{font-size:10.5pt;margin:7pt 0 3pt}
.m{margin:0 0 9pt;padding:5pt 8pt;border-left:3pt solid #ccc}
.u{border-color:#257de0;background:#eef5fd}.c{border-color:#00b894}.t{border-color:#ccc}.s{border-color:#f2a600}
.h{font-weight:bold;font-size:8.5pt;margin-bottom:3pt;break-after:avoid}.h span{font-weight:normal;color:#666;margin-left:6pt}
p,ul,ol{margin:3pt 0}pre{font:7.3pt/1.32 "DejaVu Sans Mono",monospace;white-space:pre-wrap;overflow-wrap:anywhere;background:#f6f6f6;padding:4pt;margin:3pt 0}
code{font-family:"DejaVu Sans Mono",monospace;font-size:.86em}pre code{font-size:1em}
.t pre,.s .body{color:#444}.s .body{font-size:8pt}
table{border-collapse:collapse;margin:4pt 0;font-size:8.5pt}td,th{border:.5pt solid #bbb;padding:2pt 5pt;text-align:left}
a{color:#1a5fb4;text-decoration:none;overflow-wrap:anywhere}.info td{border:none;padding:1pt 10pt 1pt 0}
"""


def md(text):
    m = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "nl2br"])
    m.preprocessors.deregister("html_block")  # mesajdaki <etiket>ler metin olarak görünsün
    m.inlinePatterns.deregister("html")
    text = re.sub(r"(?m)^(?!\s*([-*|]|\d+\.))(.+)\n(?=\s*([-*] |\d+\. ))", r"\2\n\n", text)  # liste öncesi boş satır
    return m.convert(text)


def cut(s):
    return s if len(s) <= MAX_TOOL else s[:MAX_TOOL] + f"\n… ({len(s) - MAX_TOOL} karakter kısaltıldı)"


def body(content):
    if isinstance(content, str):
        return md(content)
    out = []
    for b in content or []:
        k = b.get("type")
        if k == "text" and b.get("text", "").strip():
            out.append(md(b["text"]))
        elif k == "tool_use":
            inp = "\n".join(f"{a}: {v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)}" for a, v in b.get("input", {}).items())
            out.append(f"<p><b>[Araç: {html.escape(b.get('name', ''))}]</b></p><pre>{html.escape(cut(inp))}</pre>")
        elif k == "tool_result":
            c = b.get("content")
            if isinstance(c, list):
                c = "\n".join(x.get("text", "[görsel]") for x in c if isinstance(x, dict))
            out.append(f"<pre>{html.escape(cut(str(c or '(boş)')))}</pre>")
        elif k == "image":
            out.append("<p><i>[görsel]</i></p>")
    return "".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--projects-dir", default=str(Path.home() / ".claude" / "projects"))
    ap.add_argument("--out", default=str(OUT / "yz_kullanim_raporu.pdf"))
    ap.add_argument("--chrome", default="google-chrome")
    ap.add_argument("--arac", default="Claude Code (VS Code eklentisi)", help="PDF başındaki araç adı")
    args = ap.parse_args()
    key = re.sub(r"[^A-Za-z0-9]", "-", str(ROOT))
    files = sorted(f for d in Path(args.projects_dir).expanduser().iterdir()
                   if d.is_dir() and (d.name == key or ROOT.name in d.name) for f in d.glob("*.jsonl"))
    msgs = []
    for f in files:
        for line in f.open(encoding="utf-8"):
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            if r.get("type") in ("user", "assistant") and r.get("message") and r.get("timestamp"):
                msgs.append(r)
    msgs.sort(key=lambda r: r["timestamp"])
    parts, n = [], Counter()
    for r in msgs:
        b = body(r["message"].get("content"))
        if not b.strip():
            continue
        role = role_of(r)
        n[role] += 1
        parts.append(f'<div class="m {CLS[role]}"><div class="h">{role}<span>{ts(r["timestamp"]):%d.%m.%Y %H:%M:%S}</span></div>'
                     f'<div class="body">{b}</div></div>')
    info = [("Proje", "SFT Ensembles, Kolektif Öğrenme 2026/1"), ("Hazırlayan", "Muhammet Emin Aydınalp"),
            ("Araç", args.arac), ("Oturum sayısı", len(files)),
            ("Tarih aralığı", f'{ts(msgs[0]["timestamp"]):%d.%m.%Y %H:%M} – {ts(msgs[-1]["timestamp"]):%d.%m.%Y %H:%M} (Türkiye saati)'),
            ("Kullanıcı mesajı", n["Kullanıcı"]), ("Claude kaydı", f'{n["Claude"]} (yanıtlar ve araç çağrıları)')]
    doc = (f'<!doctype html><html lang="tr"><meta charset="utf-8"><title>YZ Kullanım Raporu</title><style>{CSS}</style>'
           '<h1>YZ Kullanım Raporu: Tüm Diyaloglar</h1><table class="info">'
           + "".join(f"<tr><td><b>{a}</b></td><td>{html.escape(str(v))}</td></tr>" for a, v in info) + "</table>"
           f"<p>Mavi kutular kullanıcının mesajlarıdır. Turuncu çizgili kayıtları sistem otomatik üretir (arka plan bildirimleri, "
           f"uzayan konuşmanın özetleri). Kullanıcı ve Claude mesajları tam metindir. {MAX_TOOL} karakterden uzun araç "
           "girdileri ve çıktıları kısaltılmıştır, modelin iç düşünme metni dahil değildir.</p>" + "".join(parts) + "</html>")
    with tempfile.TemporaryDirectory(dir=Path.home()) as d:
        h = Path(d) / "yz.html"
        h.write_text(doc, encoding="utf-8")
        subprocess.run([args.chrome, "--headless", "--disable-gpu", f"--user-data-dir={d}/profil", "--no-pdf-header-footer",
                        f"--print-to-pdf={Path(args.out).resolve()}", h.as_uri()], check=True, capture_output=True, timeout=300)
    print(dict(n), "→", args.out, f"{Path(args.out).stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()

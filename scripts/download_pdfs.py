#!/usr/bin/env python3
"""ÖSYM TYT/YGS kitapçıklarını data/raw/ altına indirir.

Kullanım:
    python scripts/download_pdfs.py            # hepsi
    python scripts/download_pdfs.py --only tyt_2025 tyt_2026

ÖSYM'nin güvenlik duvarı, Referer başlığı olmayan doğrudan istekleri
"Erişim Engellendi" sayfasıyla (HTML) geri çevirebiliyor. Bu yüzden önce
osym.gov.tr ana sayfası açılıp çerez alınıyor, PDF'ler Referer ile isteniyor
ve inen dosyanın gerçekten PDF olduğu (%PDF imzası) kontrol ediliyor.
Yine engellenirse: ilgili PDF'yi tarayıcıdan indirip
data/raw/<id>__<anahtar>.pdf adıyla elle koyabilirsin.
"""
import argparse
import json
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "data" / "sources.json"
RAW = ROOT / "data" / "raw"
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", help="sadece bu sınav id'leri")
    ap.add_argument("--force", action="store_true", help="var olanı yeniden indir")
    args = ap.parse_args()

    src = json.loads(SOURCES.read_text(encoding="utf-8"))
    RAW.mkdir(parents=True, exist_ok=True)

    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept-Language": "tr-TR,tr;q=0.9"})
    try:
        s.get("https://osym.gov.tr/", timeout=30)
    except requests.RequestException as e:
        print(f"[uyarı] osym.gov.tr açılamadı: {e}")

    failed = []
    for ex in src["exams"]:
        if args.only and ex["id"] not in args.only:
            continue
        for key, url in ex["files"].items():
            out = RAW / f"{ex['id']}__{key}.pdf"
            if out.exists() and not args.force and out.read_bytes()[:4] == b"%PDF":
                print(f"[var]   {out.name}")
                continue
            ok = False
            for attempt in range(3):
                try:
                    r = s.get(url, headers={"Referer": src["referer"]}, timeout=120)
                    if r.ok and r.content[:4] == b"%PDF":
                        out.write_bytes(r.content)
                        print(f"[indi]  {out.name}  ({len(r.content)/1e6:.1f} MB)")
                        ok = True
                        break
                    print(f"[deneme {attempt+1}] {out.name}: HTTP {r.status_code}, PDF değil")
                except requests.RequestException as e:
                    print(f"[deneme {attempt+1}] {out.name}: {e}")
                time.sleep(2 * (attempt + 1))
            if not ok:
                failed.append((out.name, url))
    if failed:
        print("\nİndirilemeyenler (tarayıcıdan indirip bu adlarla data/raw/ içine koy):")
        for name, url in failed:
            print(f"  {name}  <-  {url}")
        sys.exit(1)


if __name__ == "__main__":
    main()

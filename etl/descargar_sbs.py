"""Descarga archivos públicos XLS de la SBS (B-2362 y B-2332) y registra manifiesto."""
from __future__ import annotations

import argparse
import csv
import hashlib
import time
from pathlib import Path

import requests

from etl.sbs_parser import MESES

BASE_URL = "https://intranet2.sbs.gob.pe/estadistica/financiera/{y}/{M}/{c}-{mm}{y}.XLS"
HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"}


def iter_periodos(desde: str, hasta: str):
    y1, m1 = map(int, desde.split("-"))
    y2, m2 = map(int, hasta.split("-"))
    y, m = y1, m1
    while (y, m) <= (y2, m2):
        yield y, m
        m += 1
        if m == 13:
            y, m = y + 1, 1


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--desde", default="2024-01")
    ap.add_argument("--hasta", default="2026-10")
    ap.add_argument("--out", default="data/raw/sbs")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    manifest_path = out.parent / "manifest_sbs.csv"
    manifest = []
    for y, m in iter_periodos(args.desde, args.hasta):
        nombre_mes, mm = MESES[m]
        for code in ["B-2362", "B-2332"]:
            url = BASE_URL.format(y=y, M=nombre_mes, c=code, mm=mm)
            dest = out / f"{code}-{mm}{y}.XLS"
            status = "cached"
            size = dest.stat().st_size if dest.exists() else 0
            if not dest.exists():
                r = requests.get(url, headers=HEADERS, timeout=30)
                if r.status_code == 200 and len(r.content) > 1000:
                    dest.write_bytes(r.content)
                    status = "downloaded"
                    size = len(r.content)
                    time.sleep(0.1)
                else:
                    status = f"error_{r.status_code}"
            sha = hashlib.sha256(dest.read_bytes()).hexdigest() if dest.exists() else ""
            manifest.append({
                "periodo": f"{y}-{m:02d}", "codigo": code, "url": url,
                "archivo": str(dest), "estado": status, "bytes": size, "sha256": sha,
            })
    with manifest_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["periodo", "codigo", "url", "archivo", "estado", "bytes", "sha256"])
        w.writeheader()
        w.writerows(manifest)
    print(f"Manifiesto: {manifest_path} ({len(manifest)} registros)")


if __name__ == "__main__":
    main()

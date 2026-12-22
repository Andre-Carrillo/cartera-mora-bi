"""Orquesta descarga -> parseo -> CSV procesados -> carga SQL Server."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from etl import config
from etl.descargar_sbs import main as descargar_main
from etl.sbs_parser import parse_todos


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--desde", default="2024-01")
    ap.add_argument("--hasta", default="2026-10")
    ap.add_argument("--skip-download", action="store_true")
    ap.add_argument("--skip-load", action="store_true")
    args = ap.parse_args()

    if not args.skip_download:
        import sys
        sys.argv = ["descargar_sbs", "--desde", args.desde, "--hasta", args.hasta,
                    "--out", str(config.RAW_DIR)]
        descargar_main()

    print("Parseando archivos SBS...")
    df_mora, df_cartera, resumen = parse_todos(config.RAW_DIR)
    config.PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df_mora.to_csv(config.PROCESSED_DIR / "morosidad_long.csv", index=False)
    df_cartera.to_csv(config.PROCESSED_DIR / "cartera_entidades.csv", index=False)
    (config.PROCESSED_DIR / "validacion_parseo.json").write_text(
        json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Periodos: {min(resumen['periodos'])}–{max(resumen['periodos'])} | "
          f"mora={len(df_mora)} filas | cartera={len(df_cartera)} filas")

    if not args.skip_load:
        from etl.cargar_sqlserver import cargar
        cargar(df_mora, df_cartera, resumen)

    if not args.skip_load:
        from importlib import import_module
        dashboard = import_module("dashboards.generar_dashboard")
        dashboard.main()
        informe = import_module("reports.generar_informe")
        informe.main()


if __name__ == "__main__":
    main()

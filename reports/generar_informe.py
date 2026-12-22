"""Genera informe.md, informe.html e informe.pdf con los hallazgos del dataset."""
from __future__ import annotations

import subprocess
from pathlib import Path

import pandas as pd

from etl import config
from dashboards.generar_dashboard import metricas, tabla_bancos

ROOT = config.ROOT
REPORTS = ROOT / "reports"


def fmt_mm(v: float) -> str:
    return f"{v / 1000:,.1f}" if v < 1e9 else f"{v:,.0f}"


def main():
    mora = pd.read_csv(config.PROCESSED_DIR / "morosidad_long.csv")
    cartera = pd.read_csv(config.PROCESSED_DIR / "cartera_entidades.csv")
    kpi = metricas(mora, cartera)
    tb = tabla_bancos(mora, cartera, kpi["ultimo"])
    s = kpi["mora_series"]
    ult = kpi["ultimo"]
    year_ago = kpi["year_ago"]
    top4 = tb.head(4)
    sistema_nombre = "Sistema (Total Banca Múltiple)"
    cat = mora[(mora.nivel == "categoria") & (mora.entidad == sistema_nombre)]
    act = cat[cat.periodo_id == ult].set_index("categoria")["tasa_morosidad_pct"].sort_values(ascending=False)
    ant = cat[cat.periodo_id == year_ago].set_index("categoria")["tasa_morosidad_pct"] if year_ago else None
    banks_high = tb[tb.creditos_directos_miles > 1_000_000].sort_values("tasa_morosidad_pct", ascending=False).head(5)
    total_cred = tb.creditos_directos_miles.sum()

    def cat_rows():
        out = []
        for c in act.index:
            a = act[c]
            y = ant.get(c, float("nan")) if ant is not None else float("nan")
            delta = a - y if y == y else float("nan")
            out.append((c, a, y, delta))
        return out

    cat_table = "\n".join(
        f"| {c} | {a:.2f}% | {y:.2f}% | {d:+.2f} pp |" for c, a, y, d in cat_rows()
    )
    top_table = "\n".join(
        f"| {i+1} | {r.entidad} | {r.creditos_directos_miles/1000:,.1f} | {r.participacion_pct:.1f}% | "
        f"{r.tasa_morosidad_pct:.2f}% | {r.depositos_totales_miles/1000:,.1f} | {r.patrimonio_miles/1000:,.1f} |"
        for i, r in tb.head(10).iterrows()
    )
    high_table = "\n".join(
        f"| {r.entidad} | {r.creditos_directos_miles/1000:,.1f} | {r.tasa_morosidad_pct:.2f}% |"
        for _, r in banks_high.iterrows()
    )
    min_period, min_mora = int(s.idxmin()), float(s.min())
    max_period, max_mora = int(s.idxmax()), float(s.max())

    def pstr(p):
        return f"{p // 100}-{p % 100:02d}"

    md = f"""# Cartera y mora del sistema financiero peruano (banca múltiple)

**Periodo analizado:** ene-2024 a {pstr(ult)} · **Último cierre:** {pstr(ult)} · **Fuente:** SBS (cuadros B-2362 y B-2332)

## Resumen ejecutivo

- La **cartera de créditos directos** de la banca múltiple alcanzó **S/ {kpi['cartera_mm']:,.1f} millones** en {pstr(ult)}, con un crecimiento de **{kpi['cartera_var_12m']:+.1f}%** frente a {pstr(year_ago)}.
- La **tasa de morosidad del sistema** se ubicó en **{kpi['mora_sys']:.2f}%**, una variación de **{kpi['mora_var_pp']:+.2f} pp** respecto a {pstr(year_ago)}. En la serie analizada, el mínimo fue **{min_mora:.2f}%** en {pstr(min_period)} y el máximo **{max_mora:.2f}%** en {pstr(max_period)}.
- La cartera está concentrada: los **4 principales bancos** (BCP, BBVA, Interbank y Scotiabank) explican el **{top4.participacion_pct.sum():.1f}%** del total. El liderazgo es de **{tb.iloc[0].entidad}**, con **{tb.iloc[0].participacion_pct:.1f}%** de participación.
- La mora más alta entre bancos con cartera superior a S/ 1,000 millones se observa en **{banks_high.iloc[0].entidad}** ({banks_high.iloc[0].tasa_morosidad_pct:.2f}%), seguida de **{banks_high.iloc[1].entidad}** ({banks_high.iloc[1].tasa_morosidad_pct:.2f}%) y **{banks_high.iloc[2].entidad}** ({banks_high.iloc[2].tasa_morosidad_pct:.2f}%).
- Por tipo de crédito, la mayor mora del sistema está en **{act.index[0]}** ({act.iloc[0]:.2f}%), **{act.index[1]}** ({act.iloc[1]:.2f}%) y **{act.index[2]}** ({act.iloc[2]:.2f}%). La menor mora está en **{act.index[-1]}** ({act.iloc[-1]:.2f}%).

## 1. Visualizaciones

![Evolución de la mora y cartera](figuras/01_evolucion_sistema.png)

![Top 10 bancos por cartera](figuras/02_top_bancos.png)

![Mora por tipo de crédito](figuras/03_mora_categorias.png)

## 2. Ranking de bancos — {pstr(ult)}

| # | Entidad | Cartera (S/ MM) | Participación | Mora | Depósitos (S/ MM) | Patrimonio (S/ MM) |
|---|---|---|---|---|---|---|
{top_table}

## 3. Mora por tipo de crédito — sistema

| Tipo de crédito | {pstr(ult)} | {pstr(year_ago)} | Variación |
|---|---|---|---|
{cat_table}

## 4. Bancos con mayor mora (cartera > S/ 1,000 MM)

| Entidad | Cartera (S/ MM) | Mora |
|---|---|---|
{high_table}

## 5. Metodología

- **Fuentes:** SBS — cuadros **B-2362** (morosidad por tipo y modalidad de crédito por empresa bancaria) y **B-2332** (ranking de créditos, depósitos y patrimonio), descargados mensualmente desde `intranet2.sbs.gob.pe`.
- **Cobertura:** {kpi['periodos']} meses (ene-2024 a {pstr(ult)}), 20 bancos y el total del sistema. Se procesaron 68 archivos fuente (2 por mes).
- **ETL:** descarga con manifiesto (`data/raw/manifest_sbs.csv`), parseo de XLS/XLSX a CSV normalizados (`data/processed/`), carga a un esquema estrella en SQL Server (`dw.dim_periodo`, `dw.dim_entidad`, `dw.dim_tipo_credito`, `dw.fact_morosidad`, `dw.fact_cartera`).
- **Mora del sistema:** se toma la fila publicada `Total Créditos Directos` (columna `TOTAL BANCA MÚLTIPLE`), no un promedio simple de bancos.
- **Cartera total:** suma de `Créditos Directos` de los bancos reportados en B-2332 (miles de soles).
- **Participación:** calculada sobre la suma de créditos directos reportados en el mes; puede diferir levemente de la participación publicada por redondeos.

## 6. Limitaciones

- La información corresponde a **banca múltiple**; no incluye financieras, CMAC, CRAC ni Edpymes.
- Los archivos de la SBS pueden cambiar de estructura o denominación entre periodos; el parser normaliza entidades y categorías, pero cambios regulatorios pueden afectar la comparabilidad histórica (notas al pie de los cuadros SBS).
- No se incluye el mes de noviembre/diciembre de 2026 porque aún no estaba publicado al momento de la extracción.
- El análisis es descriptivo; no constituye una opinión de riesgo ni una proyección.

## 7. Reproducibilidad

```bash
# levantar SQL Server
docker compose up -d
# ejecutar pipeline completo (descarga, parseo, carga y dashboard)
python -m etl.run_pipeline
# regenerar informe
python -m reports.generar_informe
```

Código: `etl/` · SQL: `sql/` · Dashboard: `dashboards/cartera_mora_dashboard.html` · Pruebas: `pytest -q`.
"""
    (REPORTS / "informe.md").write_text(md, encoding="utf-8")

    # Convertir a HTML y PDF con una hoja de estilos simple
    try:
        import markdown
        body = markdown.markdown(md, extensions=["tables", "fenced_code"])
    except Exception:
        body = "<pre>" + md + "</pre>"
    html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<title>Cartera y mora — Informe</title>
<style>
body{{font-family:Inter,system-ui,Segoe UI,Roboto,sans-serif;max-width:900px;margin:36px auto;padding:0 24px;color:#0f172a;line-height:1.55}}
h1{{color:#1f3a68;border-bottom:2px solid #1f3a68;padding-bottom:8px}} h2{{color:#1f3a68;margin-top:30px}}
table{{border-collapse:collapse;width:100%;margin:12px 0;font-size:13px}} th{{background:#1f3a68;color:#fff;padding:7px 8px;text-align:left}}
td{{border-bottom:1px solid #e2e8f0;padding:6px 8px}} tr:nth-child(even) td{{background:#f8fafc}}
img{{max-width:100%;border:1px solid #e2e8f0;border-radius:8px;margin:10px 0}} code{{background:#f1f5f9;padding:2px 5px;border-radius:4px}}
pre{{background:#0f172a;color:#e2e8f0;padding:14px;border-radius:8px;overflow:auto}}
@media print{{body{{max-width:none;margin:12mm}}}}
</style></head><body>{body}</body></html>"""
    (REPORTS / "informe.html").write_text(html, encoding="utf-8")
    # PDF vía chromium si está disponible
    pdf = REPORTS / "informe.pdf"
    try:
        subprocess.run([
            "chromium", "--headless=new", "--no-sandbox", "--disable-gpu",
            "--no-pdf-header-footer", f"--print-to-pdf={pdf}", (REPORTS / "informe.html").as_uri()
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
    except Exception as exc:
        print("PDF no generado:", exc)
    print("Informe generado:", REPORTS / "informe.md", "|", REPORTS / "informe.html", "|", pdf if pdf.exists() else "")


if __name__ == "__main__":
    main()

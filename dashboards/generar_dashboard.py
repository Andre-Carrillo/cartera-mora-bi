"""Genera dashboard HTML interactivo y figuras PNG a partir de los CSV procesados."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import plotly.graph_objects as go

from etl import config

ACCENT = "#1F3A68"
BLUE = "#2563eb"
LIGHT = "#93c5fd"
RED = "#dc2626"
GREEN = "#16a34a"
MUTED = "#64748b"


def cargar_datos():
    mora = pd.read_csv(config.PROCESSED_DIR / "morosidad_long.csv")
    cartera = pd.read_csv(config.PROCESSED_DIR / "cartera_entidades.csv")
    return mora, cartera


def metricas(mora: pd.DataFrame, cartera: pd.DataFrame):
    sistema_nombre = "Sistema (Total Banca Múltiple)"
    pm = mora[(mora.nivel == "total") & (mora.entidad == sistema_nombre)]
    mora_sys = pm.set_index("periodo_id")["tasa_morosidad_pct"].sort_index()

    c = cartera[cartera.entidad != sistema_nombre].copy()
    agg = c.groupby("periodo_id")[["creditos_directos_miles", "depositos_totales_miles", "patrimonio_miles"]].sum()
    ultimo = int(c.periodo_id.max())
    prev = int(sorted(c.periodo_id.unique())[-2])
    year_ago = int(f"{ultimo // 100 - 1}{ultimo % 100:02d}")

    kpi = {
        "ultimo": ultimo,
        "prev": prev,
        "year_ago": year_ago,
        "cartera_mm": agg.loc[ultimo, "creditos_directos_miles"] / 1000,
        "depositos_mm": agg.loc[ultimo, "depositos_totales_miles"] / 1000,
        "patrimonio_mm": agg.loc[ultimo, "patrimonio_miles"] / 1000,
        "cartera_var_mensual": (agg.loc[ultimo, "creditos_directos_miles"] / agg.loc[prev, "creditos_directos_miles"] - 1) * 100 if prev in agg.index else None,
        "cartera_var_12m": (agg.loc[ultimo, "creditos_directos_miles"] / agg.loc[year_ago, "creditos_directos_miles"] - 1) * 100 if year_ago in agg.index else None,
        "mora_sys": float(mora_sys.loc[ultimo]),
        "mora_sys_prev": float(mora_sys.loc[prev]) if prev in mora_sys.index else None,
        "mora_sys_12m": float(mora_sys.loc[year_ago]) if year_ago in mora_sys.index else None,
        "bancos": int(c[c.periodo_id == ultimo].entidad.nunique()),
        "periodos": int(mora.periodo_id.nunique()),
        "mora_series": mora_sys,
        "cartera_series": agg,
    }
    kpi["mora_var_pp"] = kpi["mora_sys"] - kpi["mora_sys_12m"] if kpi["mora_sys_12m"] is not None else None
    return kpi


def tabla_bancos(mora: pd.DataFrame, cartera: pd.DataFrame, periodo: int) -> pd.DataFrame:
    sistema_nombre = "Sistema (Total Banca Múltiple)"
    c = cartera[(cartera.periodo_id == periodo) & (cartera.entidad != sistema_nombre)].copy()
    m = mora[(mora.periodo_id == periodo) & (mora.nivel == "total") & (mora.entidad != sistema_nombre)][["entidad", "tasa_morosidad_pct"]]
    df = c.merge(m, on="entidad", how="left")
    total = df.creditos_directos_miles.sum()
    df["participacion_pct"] = df.creditos_directos_miles / total * 100
    return df.sort_values("creditos_directos_miles", ascending=False).reset_index(drop=True)


def figuras(kpi, mora, cartera):
    fig_mora = go.Figure()
    s = kpi["mora_series"]
    x = [f"{p // 100}-{p % 100:02d}" for p in s.index]
    fig_mora.add_trace(go.Scatter(x=x, y=s.values, mode="lines+markers",
                                  line=dict(color=ACCENT, width=3), marker=dict(size=5),
                                  hovertemplate="%{x}<br>Mora: %{y:.2f}%<extra></extra>"))
    fig_mora.update_layout(yaxis_title="Mora (%)", xaxis_title=None,
                           margin=dict(l=50, r=25, t=55, b=45), height=330,
                           plot_bgcolor="white", paper_bgcolor="rgba(0,0,0,0)",
                           font=dict(family="Inter, system-ui, sans-serif", color="#0f172a"),
                           hovermode="x unified", xaxis=dict(rangeslider=dict(visible=False), nticks=10))

    agg = kpi["cartera_series"]
    xc = [f"{p // 100}-{p % 100:02d}" for p in agg.index]
    fig_cartera = go.Figure()
    fig_cartera.add_trace(go.Bar(x=xc, y=(agg["creditos_directos_miles"] / 1000).values,
                                 name="Cartera", marker_color=BLUE,
                                 hovertemplate="%{x}<br>Cartera: S/ %{y:,.0f} MM<extra></extra>"))
    fig_cartera.update_layout(yaxis_title="S/ millones", margin=dict(l=55, r=25, t=55, b=45),
                              height=330, plot_bgcolor="white", paper_bgcolor="rgba(0,0,0,0)",
                              font=dict(family="Inter, system-ui, sans-serif", color="#0f172a"),
                              xaxis=dict(nticks=10), showlegend=False)

    tb = tabla_bancos(mora, cartera, kpi["ultimo"])
    top = tb.head(10).sort_values("creditos_directos_miles")
    fig_top = go.Figure(go.Bar(
        x=(top.creditos_directos_miles / 1000).values,
        y=top.entidad,
        orientation="h",
        marker_color=ACCENT,
        text=[f"S/ {v/1000:,.1f} MM · {p:.1f}%" for v, p in zip(top.creditos_directos_miles, top.participacion_pct)],
        textposition="outside",
        cliponaxis=False,
        hovertemplate="%{y}<br>Cartera: S/ %{x:,.0f} MM<extra></extra>",
    ))
    fig_top.update_layout(xaxis_title="S/ millones", margin=dict(l=180, r=40, t=55, b=45),
                          height=420, plot_bgcolor="white", paper_bgcolor="rgba(0,0,0,0)",
                          font=dict(family="Inter, system-ui, sans-serif", color="#0f172a"),
                          xaxis=dict(range=[0, top.creditos_directos_miles.max() / 1000 * 1.62]))

    sb = tb.head(10).copy()
    fig_scatter = go.Figure()
    fig_scatter.add_trace(go.Scatter(
        x=(sb.creditos_directos_miles / 1000).values,
        y=sb.tasa_morosidad_pct.values,
        mode="markers+text",
        text=sb.entidad,
        textposition="top center",
        textfont=dict(size=8.5),
        cliponaxis=False,
        marker=dict(size=11, color=sb.tasa_morosidad_pct.values, colorscale="Reds",
                    showscale=True, colorbar=dict(title="Mora %")),
        hovertemplate="%{text}<br>Cartera: S/ %{x:,.0f} MM<br>Mora: %{y:.2f}%<extra></extra>",
    ))
    fig_scatter.update_layout(xaxis_title="Cartera (S/ millones)", yaxis_title="Mora (%)", margin=dict(l=55, r=35, t=55, b=45), height=420,
                              plot_bgcolor="white", paper_bgcolor="rgba(0,0,0,0)",
                              font=dict(family="Inter, system-ui, sans-serif", color="#0f172a"))

    cat = mora[(mora.nivel == "categoria") & (mora.entidad == "Sistema (Total Banca Múltiple)")]
    act = cat[cat.periodo_id == kpi["ultimo"]].set_index("categoria")["tasa_morosidad_pct"]
    ant = cat[cat.periodo_id == kpi["year_ago"]].set_index("categoria")["tasa_morosidad_pct"] if kpi["year_ago"] else None
    cats = act.sort_values(ascending=True).index.tolist()
    fig_cat = go.Figure()
    if ant is not None:
        fig_cat.add_trace(go.Bar(y=cats, x=[ant.get(c, 0) for c in cats],
                                 orientation="h", name=f"{kpi['year_ago'] // 100}-{kpi['year_ago'] % 100:02d}", marker_color=LIGHT))
    fig_cat.add_trace(go.Bar(y=cats, x=[act.get(c, 0) for c in cats],
                             orientation="h", name=f"{kpi['ultimo'] // 100}-{kpi['ultimo'] % 100:02d}", marker_color=ACCENT))
    fig_cat.update_layout(barmode="group", xaxis_title="Mora (%)", margin=dict(l=235, r=30, t=55, b=45),
                          height=420, plot_bgcolor="white", paper_bgcolor="rgba(0,0,0,0)",
                          font=dict(family="Inter, system-ui, sans-serif", color="#0f172a"),
                          legend=dict(orientation="h", y=-0.25, x=0.3))
    return fig_mora, fig_cartera, fig_top, fig_scatter, fig_cat, tb


def tabla_html(tb: pd.DataFrame) -> str:
    rows = []
    for i, r in tb.head(12).iterrows():
        mora = "" if pd.isna(r.tasa_morosidad_pct) else f"{r.tasa_morosidad_pct:.2f}%"
        rows.append(
            f"<tr><td>{i+1}</td><td class='left'>{r.entidad}</td>"
            f"<td>{r.creditos_directos_miles/1000:,.1f}</td>"
            f"<td>{r.participacion_pct:.1f}%</td><td>{mora}</td>"
            f"<td>{r.depositos_totales_miles/1000:,.1f}</td>"
            f"<td>{r.patrimonio_miles/1000:,.1f}</td></tr>"
        )
    head = ("<tr><th>#</th><th class='left'>Entidad</th><th>Cartera (S/ MM)</th>"
            "<th>Participación</th><th>Mora</th><th>Depósitos (S/ MM)</th>"
            "<th>Patrimonio (S/ MM)</th></tr>")
    return "<table class='data-table'>" + head + "".join(rows) + "</table>"


def figuras_png(kpi, mora, cartera):
    out = config.ROOT / "reports" / "figuras"
    out.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.grid": True, "grid.alpha": 0.25, "figure.dpi": 150})
    s = kpi["mora_series"]
    x = [f"{p // 100}-{p % 100:02d}" for p in s.index]
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.4))
    axes[0].plot(x, s.values, color=ACCENT, lw=2.2, marker="o", ms=2.5)
    axes[0].set_title("Mora total del sistema (%)")
    axes[0].set_xticks(range(0, len(x), max(1, len(x) // 5)))
    axes[0].set_xticklabels(x[::max(1, len(x) // 5)], rotation=0, fontsize=7)
    axes[0].set_ylim(max(0, s.min() - 0.3), s.max() + 0.3)
    axes[0].axhline(s.iloc[-1], color=RED, ls="--", lw=1)
    axes[0].annotate(f"{s.iloc[-1]:.2f}%", (len(x) - 1, s.iloc[-1]),
                     xytext=(-35, 8), textcoords="offset points", color=RED, fontsize=8)
    agg = kpi["cartera_series"]
    y = (agg["creditos_directos_miles"] / 1000).values
    axes[1].bar(range(len(y)), y, color=BLUE, width=0.8)
    axes[1].set_title("Cartera de créditos directos (S/ millones)")
    axes[1].set_xticks(range(0, len(y), max(1, len(y) // 5)))
    axes[1].set_xticklabels(x[::max(1, len(x) // 5)], fontsize=7)
    axes[1].annotate(f"S/ {y[-1]:,.0f} MM", (len(y) - 1, y[-1]), xytext=(-85, 5),
                     textcoords="offset points", fontsize=8, color=ACCENT)
    fig.tight_layout()
    fig.savefig(out / "01_evolucion_sistema.png", bbox_inches="tight")
    plt.close(fig)

    tb = tabla_bancos(mora, cartera, kpi["ultimo"])
    top = tb.head(10).sort_values("creditos_directos_miles")
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    bars = ax.barh(top.entidad, top.creditos_directos_miles / 1000, color=ACCENT)
    ax.set_title("Top 10 bancos por cartera de créditos directos (S/ millones)")
    ax.set_xlabel("S/ millones")
    for b, v, p in zip(bars, top.creditos_directos_miles / 1000, top.participacion_pct):
        ax.text(v + 2, b.get_y() + b.get_height() / 2, f"{v:,.0f} ({p:.1f}%)", va="center", fontsize=7)
    ax.set_xlim(0, (top.creditos_directos_miles / 1000).max() * 1.25)
    fig.tight_layout()
    fig.savefig(out / "02_top_bancos.png", bbox_inches="tight")
    plt.close(fig)

    cat = mora[(mora.nivel == "categoria") & (mora.entidad == "Sistema (Total Banca Múltiple)")]
    act = cat[cat.periodo_id == kpi["ultimo"]].set_index("categoria")["tasa_morosidad_pct"]
    ant = cat[cat.periodo_id == kpi["year_ago"]].set_index("categoria")["tasa_morosidad_pct"] if kpi["year_ago"] else None
    cats = act.sort_values().index
    fig, ax = plt.subplots(figsize=(8.5, 3.8))
    yy = range(len(cats))
    if ant is not None:
        ax.barh([y - 0.2 for y in yy], [ant.get(c, 0) for c in cats], height=0.38, color=LIGHT,
                label=f"{kpi['year_ago'] // 100}-{kpi['year_ago'] % 100:02d}")
    ax.barh([y + 0.2 for y in yy], [act.get(c, 0) for c in cats], height=0.38, color=ACCENT,
            label=f"{kpi['ultimo'] // 100}-{kpi['ultimo'] % 100:02d}")
    ax.set_yticks(list(yy)); ax.set_yticklabels(cats, fontsize=7)
    ax.set_xlabel("Mora (%)"); ax.set_title("Mora del sistema por tipo de crédito")
    ax.legend(bbox_to_anchor=(1.0, 1.0), loc="upper right", fontsize=7, frameon=False)
    fig.tight_layout()
    fig.savefig(out / "03_mora_categorias.png", bbox_inches="tight")
    plt.close(fig)


def main():
    mora, cartera = cargar_datos()
    kpi = metricas(mora, cartera)
    f_mora, f_cart, f_top, f_scat, f_cat, tb = figuras(kpi, mora, cartera)
    figuras_png(kpi, mora, cartera)

    def fig_html(fig, div_id):
        return fig.to_html(full_html=False, include_plotlyjs=False, div_id=div_id,
                           config={"displaylogo": False, "responsive": True, "displayModeBar": False})

    ult = f"{kpi['ultimo'] // 100}-{kpi['ultimo'] % 100:02d}"
    html = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cartera y Mora — Sistema Financiero Peruano</title>
<script src="https://cdn.plot.ly/plotly-4.1.1.min.js"></script>
<style>
  :root {{ --navy:#1f3a68; --blue:#2563eb; --bg:#f4f7fb; --muted:#64748b; --line:#e2e8f0; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:#0f172a; font-family:Inter,system-ui,-apple-system,Segoe UI,Roboto,sans-serif; }}
  .wrap {{ max-width:1180px; margin:0 auto; padding:28px 20px 48px; }}
  header {{ display:flex; flex-wrap:wrap; justify-content:space-between; align-items:flex-end; gap:12px; margin-bottom:22px; }}
  h1 {{ font-size:28px; margin:0 0 6px; color:var(--navy); letter-spacing:-.02em; }}
  .sub {{ color:var(--muted); font-size:13px; }}
  .badge {{ background:#e8f0ff; color:var(--navy); border:1px solid #c7d9ff; border-radius:999px; padding:7px 12px; font-size:12px; font-weight:600; }}
  .kpis {{ display:grid; grid-template-columns:repeat(5,minmax(0,1fr)); gap:12px; margin-bottom:18px; }}
  .kpi {{ background:white; border:1px solid var(--line); border-radius:14px; padding:14px 16px; box-shadow:0 2px 8px rgba(15,23,42,.04); }}
  .kpi .label {{ font-size:11px; text-transform:uppercase; letter-spacing:.08em; color:var(--muted); }}
  .kpi .value {{ font-size:24px; font-weight:700; color:var(--navy); margin:5px 0 2px; }}
  .kpi .delta {{ font-size:12px; font-weight:600; }}
  .up {{ color:var(--green,#16a34a); }} .down {{ color:#dc2626; }} .flat {{ color:var(--muted); }}
  .grid2 {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; margin-bottom:14px; }}
  .card {{ background:white; border:1px solid var(--line); border-radius:14px; padding:8px 10px 4px; box-shadow:0 2px 8px rgba(15,23,42,.04); overflow:hidden; }}
  .card h3 {{ font-size:14px; margin:8px 6px 0; color:#334155; }}
  .section-title {{ font-size:18px; color:var(--navy); margin:26px 0 10px; }}
  .data-table {{ width:100%; border-collapse:collapse; font-size:12.5px; background:white; border-radius:12px; overflow:hidden; border:1px solid var(--line); }}
  .data-table th {{ background:var(--navy); color:white; padding:9px 10px; text-align:right; font-weight:600; }}
  .data-table td {{ padding:8px 10px; text-align:right; border-top:1px solid #eef2f7; }}
  .data-table td.left, .data-table th.left {{ text-align:left; }}
  .data-table tr:nth-child(even) td {{ background:#f8fafc; }}
  footer {{ margin-top:26px; color:var(--muted); font-size:11.5px; line-height:1.5; }}
  @media (max-width: 900px) {{ .kpis {{ grid-template-columns:repeat(2,1fr); }} .grid2 {{ grid-template-columns:1fr; }} .card {{ overflow-x:auto; }} }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>Cartera y mora del sistema financiero peruano</h1>
      <div class="sub">Banca múltiple · Periodo {ult} · Serie ene-2024 a {ult} · Fuente: SBS (B-2362 / B-2332)</div>
    </div>
    <div class="badge">Actualizado al cierre {ult}</div>
  </header>

  <div class="kpis">
    <div class="kpi"><div class="label">Cartera total</div><div class="value">S/ {kpi['cartera_mm']:,.0f} MM</div>
      <div class="delta {'up' if (kpi['cartera_var_12m'] or 0) >= 0 else 'down'}">{kpi['cartera_var_12m']:+.1f}% vs. año previo</div></div>
    <div class="kpi"><div class="label">Mora del sistema</div><div class="value">{kpi['mora_sys']:.2f}%</div>
      <div class="delta {'up' if (kpi['mora_var_pp'] or 0) <= 0 else 'down'}">{kpi['mora_var_pp']:+.2f} pp vs. año previo</div></div>
    <div class="kpi"><div class="label">Depósitos totales</div><div class="value">S/ {kpi['depositos_mm']:,.0f} MM</div>
      <div class="delta flat">Banca múltiple</div></div>
    <div class="kpi"><div class="label">Patrimonio</div><div class="value">S/ {kpi['patrimonio_mm']:,.0f} MM</div>
      <div class="delta flat">Banca múltiple</div></div>
    <div class="kpi"><div class="label">Entidades analizadas</div><div class="value">{kpi['bancos']}</div>
      <div class="delta flat">{kpi['periodos']} meses de historia</div></div>
  </div>

  <div class="grid2">
    <div class="card"><h3>Evolución de la mora del sistema</h3>{fig_html(f_mora, 'fig-mora')}</div>
    <div class="card"><h3>Evolución de la cartera de créditos</h3>{fig_html(f_cart, 'fig-cartera')}</div>
  </div>
  <div class="grid2">
    <div class="card"><h3>Top 10 bancos por cartera</h3>{fig_html(f_top, 'fig-top')}</div>
    <div class="card"><h3>Cartera vs. mora por entidad</h3>{fig_html(f_scat, 'fig-scatter')}</div>
  </div>
  <div class="card" style="margin-bottom:14px"><h3>Mora por tipo de crédito: comparativo anual</h3>{fig_html(f_cat, 'fig-cat')}</div>

  <h2 class="section-title">Ranking de bancos — {ult}</h2>
  {tabla_html(tb)}
  <footer>
    Fuente: Superintendencia de Banca, Seguros y AFP (SBS). Cuadros B-2362 (morosidad por tipo de modalidad de crédito por empresa bancaria) y B-2332 (ranking de créditos, depósitos y patrimonio). Cifras en miles de soles convertidas a millones en las visualizaciones. La mora del sistema corresponde a la fila “Total Créditos Directos” publicada por la SBS. Dashboard reproducible: <code>python -m dashboards.generar_dashboard</code>.
  </footer>
</div>
</body>
</html>"""
    out = config.ROOT / "dashboards" / "cartera_mora_dashboard.html"
    out.write_text(html, encoding="utf-8")
    print(f"Dashboard generado: {out}")


if __name__ == "__main__":
    main()

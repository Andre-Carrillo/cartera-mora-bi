from pathlib import Path

import pandas as pd
import pytest

from etl.sbs_parser import parse_morosidad, parse_ranking, parse_todos, MESES

RAW = Path(__file__).resolve().parent.parent / "data" / "raw" / "sbs"

pytestmark = pytest.mark.skipif(
    not (RAW / "B-2362-oc2026.XLS").exists(),
    reason="Datos SBS no descargados; ejecuta: python -m etl.descargar_sbs",
)


def test_parse_morosidad_oct2026():
    rows = parse_morosidad(RAW / "B-2362-oc2026.XLS")
    df = pd.DataFrame(rows)
    assert set(df.nivel.unique()) == {"categoria", "subcategoria", "detalle", "total"}
    bcp = df[(df.entidad == "B. de Crédito del Perú") & (df.nivel == "total")].iloc[0]
    assert abs(bcp.tasa_morosidad_pct - 2.599863) < 1e-5
    sistema = df[(df.entidad == "Sistema (Total Banca Múltiple)") & (df.nivel == "total")].iloc[0]
    assert abs(sistema.tasa_morosidad_pct - 2.741493) < 1e-5
    assert not df.duplicated(["periodo_id", "entidad", "etiqueta"]).any()


def test_parse_ranking_oct2026():
    rows = parse_ranking(RAW / "B-2332-oc2026.XLS")
    df = pd.DataFrame(rows)
    bcp = df[df.entidad == "B. de Crédito del Perú"].iloc[0]
    assert abs(bcp.creditos_directos_miles - 141473251.033) < 0.01
    assert bcp.depositos_totales_miles > 150000000
    assert bcp.patrimonio_miles > 27000000


def test_parse_todos_historico():
    mora, cartera, resumen = parse_todos(RAW)
    assert len(resumen["periodos"]) >= 30
    assert resumen["periodos"][0] == 202401
    assert resumen["periodos"][-1] == 202610
    assert mora["entidad"].nunique() >= 20
    assert cartera["entidad"].nunique() >= 20

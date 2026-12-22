"""Parseo de archivos XLS de la SBS: morosidad (B-2362) y ranking (B-2332)."""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path
from typing import Any

import pandas as pd

MESES = {
    1: ("Enero", "en"), 2: ("Febrero", "fe"), 3: ("Marzo", "ma"),
    4: ("Abril", "ab"), 5: ("Mayo", "my"), 6: ("Junio", "jn"),
    7: ("Julio", "jl"), 8: ("Agosto", "ag"), 9: ("Setiembre", "se"),
    10: ("Octubre", "oc"), 11: ("Noviembre", "no"), 12: ("Diciembre", "di"),
}
MESES_NOMBRE = {m: v[0] for m, v in MESES.items()}

CATEGORIAS = [
    "Créditos corporativos",
    "Créditos a grandes empresas",
    "Créditos a medianas empresas",
    "Créditos pequeñas empresas",
    "Créditos a microempresas",
    "Créditos de consumo",
    "Créditos hipotecarios para vivienda",
]
SUBCATEGORIAS = {
    "Tarjetas de crédito", "Descuentos", "Préstamos", "Factoring",
    "Arrendamiento financiero y Lease-back", "Comercio exterior", "Otros",
    "Préstamos Mivivienda",
}
DETALLES = {"Préstamos revolventes", "Préstamos no revolventes", "Préstamos autos"}

ALIASES = {
    "b. de credito del peru (con sucursales en el exterior)": "B. de Crédito del Perú",
    "b. de credito del peru": "B. de Crédito del Perú",
    "interbank (con sucursales en el exterior)": "Interbank",
    "interbank": "Interbank",
    "b. bci peru": "Banco BCI Perú",
    "banco bci peru": "Banco BCI Perú",
    "banco efectiva": "B. Efectiva",
    "b. efectiva": "B. Efectiva",
    "total banca multiple": "Sistema (Total Banca Múltiple)",
    "total banca múltiple": "Sistema (Total Banca Múltiple)",
}


def fold(text: Any) -> str:
    s = unicodedata.normalize("NFKD", str(text or ""))
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", s).strip().lower()


def limpiar_nombre(raw: Any) -> str:
    s = re.sub(r"\s+", " ", str(raw or "")).strip()
    s = re.sub(r"\*+$", "", s).strip()
    return s


def nombre_entidad(raw: Any) -> str:
    s = limpiar_nombre(raw)
    key = fold(s)
    return ALIASES.get(key, s)


def _numero(val: Any) -> float | None:
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return None
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip()
    if s in {"", "-", "–", "—", "nan", "NaN"}:
        return None
    s = s.replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None


def _periodo_archivo(path: Path, codigo: str) -> int:
    """Extrae YYYYMM desde el nombre, p. ej. B-2362-oc2026.XLS."""
    m = re.search(r"-([a-z]{2})(\d{4})", path.stem.lower())
    if not m:
        raise ValueError(f"No se pudo inferir periodo de {path.name}")
    mm = next(k for k, v in MESES.items() if v[1] == m.group(1))
    return int(m.group(2)) * 100 + mm


def parse_morosidad(path: Path) -> list[dict]:
    periodo = _periodo_archivo(path, "B-2362")
    df = pd.read_excel(path, sheet_name=0, header=None)
    header_row = None
    for i in range(min(15, len(df))):
        if limpiar_nombre(df.iloc[i, 0]).lower() == "concepto":
            header_row = i
            break
    if header_row is None:
        raise ValueError(f"Sin fila 'Concepto' en {path.name}")
    bank_cols = [(j, nombre_entidad(df.iloc[header_row, j])) for j in range(1, df.shape[1])
                 if str(df.iloc[header_row, j]).strip() not in ("", "nan")]

    rows: list[dict] = []
    current_cat: str | None = None
    current_sub: str | None = None
    for i in range(header_row + 1, len(df)):
        raw = df.iloc[i, 0]
        if pd.isna(raw):
            continue
        original = str(raw)
        clean = limpiar_nombre(original).rstrip("*").strip()
        # limpiar asteriscos y notas
        clean = re.sub(r"\*+$", "", clean).strip()
        if clean in {"Otros 1/", "Otros 1"}:
            clean = "Otros"
        # ignorar notas al pie
        if original.lstrip().startswith(("*", "(", "Nota", "La información")):
            continue
        if clean.lower() in {"nota", "nota:", "fuente:", "fuente"} or len(clean) > 80:
            continue

        nivel = None
        categoria = subcategoria = detalle = None
        if fold(clean) == fold("Total Créditos Directos"):
            nivel = "total"
        elif clean in CATEGORIAS:
            nivel = "categoria"
            categoria = clean
            current_cat = clean
            current_sub = None
        elif clean in SUBCATEGORIAS:
            nivel = "subcategoria"
            categoria = current_cat
            subcategoria = clean
            current_sub = clean
        elif clean in DETALLES:
            nivel = "detalle"
            categoria = current_cat
            subcategoria = current_sub
            detalle = clean
        else:
            continue

        if nivel == "total":
            etiqueta = "Total Créditos Directos"
        elif nivel == "categoria":
            etiqueta = categoria
        elif nivel == "subcategoria":
            etiqueta = f"{categoria} / {subcategoria}"
        else:
            etiqueta = f"{categoria} / {subcategoria} / {detalle}"

        for j, entidad in bank_cols:
            tasa = _numero(df.iloc[i, j])
            if tasa is None:
                continue
            rows.append({
                "periodo_id": periodo,
                "entidad": entidad,
                "nivel": nivel,
                "categoria": categoria,
                "subcategoria": subcategoria,
                "detalle": detalle,
                "etiqueta": etiqueta,
                "tasa_morosidad_pct": tasa,
            })
    return rows


def parse_ranking(path: Path) -> list[dict]:
    periodo = _periodo_archivo(path, "B-2332")
    df = pd.read_excel(path, sheet_name=0, header=None)
    secciones = {
        "Créditos Directos": "creditos_directos_miles",
        "Depósitos Totales": "depositos_totales_miles",
        "Patrimonio": "patrimonio_miles",
    }
    datos: dict[str, dict[str, float | None]] = {}
    seccion_actual = None
    for i in range(len(df)):
        c0 = limpiar_nombre(df.iloc[i, 0])
        if c0 in secciones:
            seccion_actual = secciones[c0]
            continue
        if seccion_actual is None:
            continue
        # cortar en fuente/nota
        if c0.lower().startswith(("fuente", "no incluye")):
            seccion_actual = None
            continue
        rank = _numero(df.iloc[i, 0])
        nombre_raw = df.iloc[i, 2] if df.shape[1] > 2 else None
        if rank is None or pd.isna(nombre_raw) or not str(nombre_raw).strip():
            continue
        entidad = nombre_entidad(nombre_raw)
        monto = _numero(df.iloc[i, 3]) if df.shape[1] > 3 else None
        part = _numero(df.iloc[i, 4]) if df.shape[1] > 4 else None
        d = datos.setdefault(entidad, {
            "periodo_id": periodo, "entidad": entidad,
            "creditos_directos_miles": None, "depositos_totales_miles": None,
            "patrimonio_miles": None, "participacion_creditos_pct": None,
        })
        d[seccion_actual] = monto
        if seccion_actual == "creditos_directos_miles":
            d["participacion_creditos_pct"] = part
    return list(datos.values())


def parse_todos(raw_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    mora_rows, cartera_rows = [], []
    files_mora = sorted(raw_dir.glob("B-2362-*.XLS"))
    files_cartera = sorted(raw_dir.glob("B-2332-*.XLS"))
    for f in files_mora:
        mora_rows.extend(parse_morosidad(f))
    for f in files_cartera:
        cartera_rows.extend(parse_ranking(f))
    df_mora = pd.DataFrame(mora_rows)
    df_cartera = pd.DataFrame(cartera_rows)
    resumen = {
        "archivos_morosidad": len(files_mora),
        "archivos_cartera": len(files_cartera),
        "filas_morosidad": len(df_mora),
        "filas_cartera": len(df_cartera),
        "periodos": sorted(df_mora["periodo_id"].unique().tolist()) if len(df_mora) else [],
        "entidades": sorted(df_mora["entidad"].unique().tolist()) if len(df_mora) else [],
    }
    return df_mora, df_cartera, resumen

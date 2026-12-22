"""Carga los CSV procesados al Data Warehouse en SQL Server."""
from __future__ import annotations

import calendar
import re
import time
from pathlib import Path

import pandas as pd
import pymssql

from etl import config
from etl.sbs_parser import MESES_NOMBRE


def _connect(database: str, autocommit: bool = True):
    return pymssql.connect(
        server=config.MSSQL_HOST, port=config.MSSQL_PORT,
        user=config.MSSQL_USER, password=config.MSSQL_PASSWORD,
        database=database, autocommit=autocommit, login_timeout=15,
        timeout=60,
    )


def esperar_sql(seconds: int = 90):
    t0 = time.time()
    last = None
    while time.time() - t0 < seconds:
        try:
            with _connect("master") as conn:
                cur = conn.cursor()
                cur.execute("SELECT 1")
                cur.fetchone()
                return
        except Exception as exc:
            last = exc
            time.sleep(2)
    raise RuntimeError(f"SQL Server no respondió en {seconds}s: {last}")


def crear_base_si_no_existe():
    with _connect("master") as conn:
        cur = conn.cursor()
        cur.execute("IF DB_ID(%s) IS NULL EXEC('CREATE DATABASE [' + %s + ']')",
                    (config.MSSQL_DATABASE, config.MSSQL_DATABASE))


def ejecutar_sql_archivo(conn, path: Path):
    sql = path.read_text(encoding="utf-8")
    batches = [b.strip() for b in re.split(r"(?im)^\s*GO\s*$", sql) if b.strip()]
    cur = conn.cursor()
    for batch in batches:
        cur.execute(batch)
    conn.commit()


def cargar(df_mora: pd.DataFrame, df_cartera: pd.DataFrame, resumen: dict) -> None:
    esperar_sql()
    crear_base_si_no_existe()
    with _connect(config.MSSQL_DATABASE) as conn:
        ejecutar_sql_archivo(conn, config.SQL_DIR / "ddl" / "01_schema.sql")
        ejecutar_sql_archivo(conn, config.SQL_DIR / "ddl" / "02_views.sql")
        cur = conn.cursor()
        # limpiar (orden por FKs)
        for tabla in ["dw.fact_morosidad", "dw.fact_cartera", "dw.dim_tipo_credito",
                      "dw.dim_entidad", "dw.dim_periodo"]:
            cur.execute(f"DELETE FROM {tabla}")
        conn.commit()

        periodos = sorted(set(df_mora["periodo_id"].astype(int)) | set(df_cartera["periodo_id"].astype(int)))
        rows_periodo = []
        for p in periodos:
            y, m = divmod(p, 100)
            fecha = f"{y:04d}-{m:02d}-{calendar.monthrange(y, m)[1]:02d}"
            rows_periodo.append((p, fecha, y, m, MESES_NOMBRE[m], (m - 1) // 3 + 1))
        cur.executemany(
            "INSERT INTO dw.dim_periodo(periodo_id, fecha, anio, mes, nombre_mes, trimestre) VALUES (%s,%s,%s,%s,%s,%s)",
            rows_periodo,
        )

        entidades = sorted(set(df_mora["entidad"]) | set(df_cartera["entidad"]))
        cur.executemany(
            "INSERT INTO dw.dim_entidad(nombre, es_sistema) VALUES (%s, %s)",
            [(e, 1 if e.startswith("Sistema") else 0) for e in entidades],
        )
        cur.execute("SELECT entidad_id, nombre FROM dw.dim_entidad")
        ent_map = {nombre: eid for eid, nombre in cur.fetchall()}

        tipos = (df_mora[["nivel", "categoria", "subcategoria", "detalle", "etiqueta"]]
                 .drop_duplicates("etiqueta").sort_values(["nivel", "etiqueta"]))
        cur.executemany(
            "INSERT INTO dw.dim_tipo_credito(nivel, categoria, subcategoria, detalle, etiqueta) VALUES (%s,%s,%s,%s,%s)",
            [(r.nivel, r.categoria if pd.notna(r.categoria) else None,
              r.subcategoria if pd.notna(r.subcategoria) else None,
              r.detalle if pd.notna(r.detalle) else None, r.etiqueta)
             for r in tipos.itertuples(index=False)],
        )
        cur.execute("SELECT tipo_credito_id, etiqueta FROM dw.dim_tipo_credito")
        tipo_map = {et: tid for tid, et in cur.fetchall()}

        # hechos de mora en lotes
        cur.executemany(
            "INSERT INTO dw.fact_morosidad(periodo_id, entidad_id, tipo_credito_id, tasa_morosidad_pct) VALUES (%s,%s,%s,%s)",
            [(int(r.periodo_id), ent_map[r.entidad], tipo_map[r.etiqueta], float(r.tasa_morosidad_pct))
             for r in df_mora.itertuples(index=False)],
        )

        cur.executemany(
            """INSERT INTO dw.fact_cartera
               (periodo_id, entidad_id, creditos_directos_miles, depositos_totales_miles,
                patrimonio_miles, participacion_creditos_pct)
               VALUES (%s,%s,%s,%s,%s,%s)""",
            [(int(r.periodo_id), ent_map[r.entidad],
              None if pd.isna(r.creditos_directos_miles) else float(r.creditos_directos_miles),
              None if pd.isna(r.depositos_totales_miles) else float(r.depositos_totales_miles),
              None if pd.isna(r.patrimonio_miles) else float(r.patrimonio_miles),
              None if pd.isna(r.participacion_creditos_pct) else float(r.participacion_creditos_pct))
             for r in df_cartera.itertuples(index=False)],
        )
        cur.execute(
            """INSERT INTO dw.etl_log(archivos_mora, archivos_cartera, filas_mora, filas_cartera, periodos, estado)
               VALUES (%s,%s,%s,%s,%s,%s)""",
            (resumen.get("archivos_morosidad"), resumen.get("archivos_cartera"),
             len(df_mora), len(df_cartera), len(periodos), "OK"),
        )
        conn.commit()
        cur.execute("SELECT COUNT(*) FROM dw.fact_morosidad")
        n_mora = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM dw.fact_cartera")
        n_cart = cur.fetchone()[0]
        print(f"Carga SQL Server OK: fact_morosidad={n_mora}, fact_cartera={n_cart}")

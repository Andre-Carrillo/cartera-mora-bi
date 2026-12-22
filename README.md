# Cartera y mora del sistema financiero peruano — SQL Server + Power BI

**Grupo 1 — Data Analytics / Business Intelligence**

Pipeline reproducible y dashboard ejecutivo para analizar **cartera, mora, depósitos y patrimonio de la banca múltiple peruana** con datos públicos de la SBS (cuadros **B-2362** y **B-2332**), desde la descarga hasta SQL Server, un dashboard interactivo y un informe ejecutivo.

![Dashboard preview](docs/capturas/dashboard_preview.png)

## Resultados principales (cierre oct-2026)

- **Cartera total:** S/ 412,125 millones (+12.9% vs. oct-2025).
- **Mora del sistema:** **2.74%** (−0.65 pp vs. oct-2025).
- **Concentración:** BCP 34.3%, BBVA 21.4%, Interbank 13.6% y Scotiabank 12.9% (82.2% del total).
- **Mayor mora entre bancos con cartera > S/ 1,000 MM:** Compartamos Banco (5.31%), B. Pichincha (4.53%) y BANCOM (4.36%).
- **Mora por tipo de crédito:** pequeñas empresas (8.48%), medianas empresas (6.33%) y microempresas (5.55%); la menor es corporativos (0.11%).
- **Cobertura:** 34 meses (ene-2024 a oct-2026), 20 bancos + total del sistema, 68 archivos SBS.
- **Datos cargados en SQL Server:** `fact_morosidad` 18,186 filas · `fact_cartera` 622 filas · `dim_tipo_credito` 52 tipos.

## Entregables

| Entregable | Ubicación |
|---|---|
| Dashboard interactivo (HTML autocontenido) | [`dashboards/cartera_mora_dashboard.html`](dashboards/cartera_mora_dashboard.html) |
| Informe ejecutivo | [`reports/informe.pdf`](reports/informe.pdf) · [`reports/informe.md`](reports/informe.md) |
| Modelo SQL Server + vistas | `sql/ddl/01_schema.sql`, `sql/ddl/02_views.sql` |
| ETL (descarga, parseo, carga) | `etl/` |
| Modelo Power BI + medidas DAX | [`dashboards/power_bi_model.md`](dashboards/power_bi_model.md), [`dashboards/dax_measures.dax`](dashboards/dax_measures.dax) |
| Consultas de validación y KPIs | `sql/queries/validaciones.sql`, `sql/queries/kpis.sql` |
| Pruebas | `tests/test_parser.py` |
| Documentación | [`docs/fuentes.md`](docs/fuentes.md), [`docs/arquitectura.md`](docs/arquitectura.md), [`docs/diccionario_datos.md`](docs/diccionario_datos.md) |

## Stack

Python 3.12 · pandas · requests · SQL Server 2022 (Docker, Express) · T-SQL · Power BI (modelo/DAX) · Plotly · Matplotlib · pytest.

## Inicio rápido

```bash
# 1. Entorno Python
uv venv --python 3.12 .venv
uv pip install -r requirements.txt

# 2. Variables de entorno y SQL Server
cp .env.example .env
docker compose up -d

# 3. Pipeline completo: descarga -> parseo -> SQL Server -> dashboard -> informe
.venv/bin/python -m etl.run_pipeline

# 4. Pruebas
.venv/bin/python -m pytest -q

# 5. Abrir dashboard / informe
xdg-open dashboards/cartera_mora_dashboard.html
xdg-open reports/informe.pdf
```

También se puede usar `make up`, `make pipeline`, `make test` (ver `Makefile`).

## Arquitectura

```
SBS (XLS/XLSX) ──► etl/descargar_sbs.py ──► data/raw/sbs + manifest
                         │
                         ▼
                  etl/sbs_parser.py
                         │
       data/processed/morosidad_long.csv
       data/processed/cartera_entidades.csv
                         │  etl/cargar_sqlserver.py
                         ▼
       SQL Server (Docker) · esquema dw
       dim_periodo · dim_entidad · dim_tipo_credito
       fact_morosidad · fact_cartera · vistas
                         │
            ┌────────────┴────────────┐
            ▼                         ▼
 dashboards/generar_dashboard.py   reports/generar_informe.py
 (HTML Plotly + PNG)               (MD / HTML / PDF)
```

### Esquema estrella

- `dw.dim_periodo` (periodo_id, fecha, año, mes, trimestre)
- `dw.dim_entidad` (entidad_id, nombre, es_sistema)
- `dw.dim_tipo_credito` (tipo_credito_id, nivel, categoría, subcategoría, detalle, etiqueta)
- `dw.fact_morosidad` (periodo, entidad, tipo_credito, tasa_morosidad_pct)
- `dw.fact_cartera` (periodo, entidad, créditos directos, depósitos, patrimonio, participación)
- Vistas: `vw_mora_total_banco`, `vw_mora_categoria`, `vw_cartera_banco`, `vw_banco_periodo`, `vw_mora_sistema_categoria`

### Decisiones clave

- **Sin doble conteo:** la mora se analiza por nivel (`total` para sistema/banco, `categoria` o `subcategoria` para producto) y no se suman niveles.
- **Normalización de entidades:** se unifican nombres con sucursales en el exterior y cambios de denominación (BCI, Efectiva, entre otros) mediante alias documentados.
- **Mora del sistema:** se usa la fila oficial `Total Créditos Directos` publicada por la SBS, no un promedio simple.
- **Reproducibilidad:** los datos crudos se descargan con `etl/descargar_sbs.py` y se registran con URL/fecha/SHA-256 en `data/raw/manifest_sbs.csv`; el pipeline es idempotente y registra cada carga en `dw.etl_log`. Los archivos de datos no se versionan.

## Calidad y pruebas

- `pytest -q` → **3 passed** (parseo de mora, ranking y cobertura histórica; valores de control de BCP y sistema).
- `19` entidades de prueba en SQL Server (20 bancos + sistema), `34` periodos, sin duplicados en la clave de hechos.
- Consultas de control en `sql/queries/validaciones.sql`.

## Notas y limitaciones

- La información corresponde a **banca múltiple**; no incluye financieras, CMAC, CRAC ni Edpymes.
- El dashboard HTML es la visualización interactiva reproducible en este entorno Linux; para Power BI Desktop se incluyen el modelo SQL, el documento de relaciones y las medidas DAX (`dashboards/`). El archivo binario `.pbix` no se versiona.
- La serie puede verse afectada por cambios regulatorios y reclasificaciones de la SBS; revisar notas al pie de los cuadros originales (ver `docs/fuentes.md`).

## Deploy

### GitHub Actions → GitHub Pages
El workflow [`.github/workflows/deploy.yml`](.github/workflows/deploy.yml) descarga los datos SBS, ejecuta las pruebas, regenera dashboard/informe y publica `site/` en GitHub Pages en cada push a `main`, manualmente o con refresco mensual programado.

- URL de producción: `https://andre-carrillo.github.io/cartera-mora-bi/`
- El dashboard publicado es estático (HTML + Plotly CDN); no requiere SQL Server en producción.

### Vercel (opcional)
El repo incluye `vercel.json` con el build command que regenera el dashboard y publica `site/`. Basta importar el repositorio en Vercel (framework "Other"); no necesita variables de entorno para el deploy estático.

> Nota: SQL Server se usa solo para el pipeline/desarrollo local; en producción solo se publica el HTML generado.

## Autor

Julio Andre Carrillo Montero · [github.com/Andre-Carrillo](https://github.com/Andre-Carrillo)

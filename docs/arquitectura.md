# Arquitectura del proyecto

```
SBS intranet (XLS/XLSX)
        │  etl/descargar_sbs.py  (manifiesto + hash)
        ▼
data/raw/sbs/*.XLS
        │  etl/sbs_parser.py  (pandas + xlrd/openpyxl)
        ▼
data/processed/morosidad_long.csv
data/processed/cartera_entidades.csv
        │  etl/cargar_sqlserver.py (pymssql)
        ▼
SQL Server (Docker) — esquema dw
  dim_periodo ──< fact_morosidad >── dim_entidad
       │                 │
       │                 └──< dim_tipo_credito
       └──────────< fact_cartera >── dim_entidad
        │
        ├── vistas: vw_mora_total_banco, vw_mora_categoria, vw_cartera_banco, vw_banco_periodo
        │
        ├── dashboards/generar_dashboard.py → HTML interactivo + PNG
        └── reports/generar_informe.py → informe.md / .html / .pdf
```

## Componentes

| Componente | Archivo | Rol |
|---|---|---|
| Configuración | `.env` / `etl/config.py` | Credenciales SQL Server y rutas |
| Infraestructura | `docker-compose.yml` | SQL Server 2022 Express en contenedor |
| Ingesta | `etl/descargar_sbs.py` | Descarga y manifiesto de archivos SBS |
| Parseo | `etl/sbs_parser.py` | Normalización de entidades, jerarquía de créditos y métricas |
| Carga | `etl/cargar_sqlserver.py` | Crea base/esquema, limpia y carga dimensiones/hechos |
| Orquestación | `etl/run_pipeline.py` | Ejecuta todo el flujo end-to-end |
| DDL/vistas | `sql/ddl/01_schema.sql`, `02_views.sql` | Modelo estrella y vistas de consumo |
| Dashboard | `dashboards/generar_dashboard.py`, `.html`, `dax_measures.dax` | Visualización interactiva y modelo Power BI |
| Informe | `reports/generar_informe.py`, `informe.md/.html/.pdf` | Hallazgos y metodología |
| Pruebas | `tests/test_parser.py` | Validación de parseo y cifras de control |

## Decisiones de diseño

- **Reproducibilidad:** los archivos crudos se versionan (son pequeños y públicos) y el manifiesto registra hash; cualquier corrida puede repetirse sin red.
- **Modelo estrella:** permite filtrar por periodo, entidad y tipo de crédito sin ambigüedad de niveles.
- **Doble nivel en mora:** se distinguen `total`, `categoria`, `subcategoria` y `detalle` para evitar sumar niveles y contar doble.
- **Carga idempotente:** el loader limpia hechos/dimensiones antes de insertar y registra cada ejecución en `dw.etl_log`.
- **Dashboard portable:** el `.pbix` no se versiona; se entrega un HTML interactivo autocontenido + medidas DAX listas para Power BI Desktop.

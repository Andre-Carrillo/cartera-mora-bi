# Modelo para Power BI Desktop

El modelo SQL Server (`dw`) está listo para conectarse desde Power BI Desktop. Las relaciones son:

- `dw.dim_periodo[periodo_id]` 1 → * `dw.fact_cartera[periodo_id]`
- `dw.dim_entidad[entidad_id]` 1 → * `dw.fact_cartera[entidad_id]`
- `dw.dim_periodo[periodo_id]` 1 → * `dw.fact_morosidad[periodo_id]`
- `dw.dim_entidad[entidad_id]` 1 → * `dw.fact_morosidad[entidad_id]`
- `dw.dim_tipo_credito[tipo_credito_id]` 1 → * `dw.fact_morosidad[tipo_credito_id]`

## Pasos sugeridos
1. `Obtener datos → SQL Server` y elegir la base `CarteraMoraDW`.
2. Importar `dw.vw_banco_periodo`, `dw.vw_mora_total_banco`, `dw.vw_mora_categoria` y `dw.dim_periodo`.
3. Marcar `dim_periodo[fecha]` como tabla de fechas.
4. Crear las medidas de `dashboards/dax_measures.dax`.
5. Páginas: **Resumen ejecutivo**, **Bancos** (segmentación por entidad), **Productos** (categoría con `nivel='categoria'`), **Calidad** (conteos/etl_log).
6. Publicar o exportar PDF. El repo incluye `dashboards/cartera_mora_dashboard.html` como vista interactiva equivalente.

> `requirements.txt` no incluye Power BI Desktop (es aplicación de escritorio Windows). El `.pbix` no se versiona; el modelo y las medidas están documentados y versionados.

## Tema visual sugerido
- Azul principal `#1F3A68`, azul de datos `#2563EB`, mora/alertas `#DC2626`, fondo `#F4F7FB`, gris texto `#64748B`.

# Dashboard de cartera y mora con SQL Server + Power BI

**Grupo 1 — Data Analytics / Business Intelligence**

Dashboard ejecutivo y pipeline reproducible para analizar cartera, mora y evolución de colocaciones del sistema financiero peruano usando datos públicos de la SBS/BCRP.

## Alcance

- Ingesta de series públicas de colocaciones, cartera y mora por tipo de entidad/periodo.
- Modelo relacional en SQL Server (staging → dimensiones → hechos → marts).
- Dashboard en Power BI con KPIs, evolución mensual, ranking y drill-through.
- Informe breve con hallazgos y limitaciones.

## Stack

Python · SQL Server (Docker) · T-SQL · Power BI (DAX, Power Query) · Excel · Git

## Estado

Fase 0 — planificación inicial. Ver [`PLAN.md`](./PLAN.md).

## Plan

El plan completo por fases, entregables y criterios de aceptación está en [`PLAN.md`](./PLAN.md).

## Estructura

```
cartera-mora-bi/
├── sql/ddl/
├── sql/queries/
├── etl/
├── dashboards/
├── reports/
├── docs/
├── data/raw/
├── data/processed/
├── data/interim/
├── README.md
└── PLAN.md
```

## Autor

Julio Andre Carrillo Montero · [github.com/Andre-Carrillo](https://github.com/Andre-Carrillo)

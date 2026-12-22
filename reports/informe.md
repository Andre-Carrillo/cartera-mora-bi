# Cartera y mora del sistema financiero peruano (banca múltiple)

**Periodo analizado:** ene-2024 a 2026-10 · **Último cierre:** 2026-10 · **Fuente:** SBS (cuadros B-2362 y B-2332)

## Resumen ejecutivo

- La **cartera de créditos directos** de la banca múltiple alcanzó **S/ 412,124.7 millones** en 2026-10, con un crecimiento de **+12.9%** frente a 2025-10.
- La **tasa de morosidad del sistema** se ubicó en **2.74%**, una variación de **-0.65 pp** respecto a 2025-10. En la serie analizada, el mínimo fue **2.74%** en 2026-10 y el máximo **4.49%** en 2024-05.
- La cartera está concentrada: los **4 principales bancos** (BCP, BBVA, Interbank y Scotiabank) explican el **82.3%** del total. El liderazgo es de **B. de Crédito del Perú**, con **34.3%** de participación.
- La mora más alta entre bancos con cartera superior a S/ 1,000 millones se observa en **Compartamos Banco** (5.31%), seguida de **B. Pichincha** (4.53%) y **BANCOM** (4.36%).
- Por tipo de crédito, la mayor mora del sistema está en **Créditos pequeñas empresas** (8.48%), **Créditos a medianas empresas** (6.33%) y **Créditos a microempresas** (5.55%). La menor mora está en **Créditos corporativos** (0.11%).

## 1. Visualizaciones

![Evolución de la mora y cartera](figuras/01_evolucion_sistema.png)

![Top 10 bancos por cartera](figuras/02_top_bancos.png)

![Mora por tipo de crédito](figuras/03_mora_categorias.png)

## 2. Ranking de bancos — 2026-10

| # | Entidad | Cartera (S/ MM) | Participación | Mora | Depósitos (S/ MM) | Patrimonio (S/ MM) |
|---|---|---|---|---|---|---|
| 1 | B. de Crédito del Perú | 141,473.3 | 34.3% | 2.60% | 153,409.7 | 27,535.3 |
| 2 | B. BBVA Perú | 88,264.2 | 21.4% | 2.63% | 92,048.5 | 15,981.6 |
| 3 | Interbank | 56,215.9 | 13.6% | 2.06% | 58,190.6 | 10,478.2 |
| 4 | Scotiabank Perú | 53,120.6 | 12.9% | 3.46% | 47,344.5 | 11,590.3 |
| 5 | B. Interamericano de Finanzas | 16,037.8 | 3.9% | 3.04% | 17,089.5 | 2,384.8 |
| 6 | Mibanco | 15,685.3 | 3.8% | 3.79% | 11,805.7 | 2,923.7 |
| 7 | B. Pichincha | 7,035.0 | 1.7% | 4.53% | 6,899.7 | 1,275.1 |
| 8 | B. Santander Perú | 6,150.6 | 1.5% | 2.25% | 7,466.9 | 1,522.8 |
| 9 | Compartamos Banco | 4,930.1 | 1.2% | 5.31% | 3,449.9 | 1,396.2 |
| 10 | B. GNB | 4,514.3 | 1.1% | 2.06% | 4,742.0 | 960.1 |

## 3. Mora por tipo de crédito — sistema

| Tipo de crédito | 2026-10 | 2025-10 | Variación |
|---|---|---|---|
| Créditos pequeñas empresas | 8.48% | 10.01% | -1.52 pp |
| Créditos a medianas empresas | 6.33% | 11.76% | -5.43 pp |
| Créditos a microempresas | 5.55% | 4.39% | +1.16 pp |
| Créditos de consumo | 2.42% | 2.93% | -0.51 pp |
| Créditos hipotecarios para vivienda | 2.39% | 2.73% | -0.34 pp |
| Créditos a grandes empresas | 1.89% | 2.24% | -0.35 pp |
| Créditos corporativos | 0.11% | 0.10% | +0.02 pp |

## 4. Bancos con mayor mora (cartera > S/ 1,000 MM)

| Entidad | Cartera (S/ MM) | Mora |
|---|---|---|
| Compartamos Banco | 4,930.1 | 5.31% |
| B. Pichincha | 7,035.0 | 4.53% |
| BANCOM | 1,805.1 | 4.36% |
| Mibanco | 15,685.3 | 3.79% |
| Scotiabank Perú | 53,120.6 | 3.46% |

## 5. Metodología

- **Fuentes:** SBS — cuadros **B-2362** (morosidad por tipo y modalidad de crédito por empresa bancaria) y **B-2332** (ranking de créditos, depósitos y patrimonio), descargados mensualmente desde `intranet2.sbs.gob.pe`.
- **Cobertura:** 34 meses (ene-2024 a 2026-10), 20 bancos y el total del sistema. Se procesaron 68 archivos fuente (2 por mes).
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

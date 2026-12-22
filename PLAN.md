> **Estado: v1 completada** — pipeline, SQL Server, dashboard, informe y pruebas implementados y verificados (oct-2026).

# Plan del proyecto — Dashboard de cartera y mora (SQL Server + Power BI)

## 1. Objetivo
Construir un pipeline reproducible y un dashboard ejecutivo que permita monitorear cartera, mora y evolución de colocaciones del sistema financiero peruano por tipo de entidad, producto y región, usando datos públicos.

## 2. Preguntas de negocio
- ¿Cómo evolucionan la cartera y la mora por tipo de entidad en los últimos periodos?
- ¿Qué segmentos concentran mayor mora y cómo cambia su participación?
- ¿Qué entidades muestran deterioro o mejora relativa?
- ¿Cómo se compara la mora por producto (consumo, MYPE, hipotecario, etc.)?

## 3. Datos y fuentes
- **SBS:** estadísticas y publicaciones de cartera, créditos y mora (https://www.sbs.gob.pe/estadisticas-y-publicaciones).
- **BCRP:** series macro/monetarias de apoyo (https://www.bcrp.gob.pe).
- Guardar una copia en `data/raw/` con fecha de descarga y diccionario de variables en `docs/fuentes.md`.

## 4. Stack
Python (requests/pandas/sqlalchemy/pyodbc) · SQL Server en Docker · T-SQL · Power BI Desktop · Excel/CSV · Git/GitHub.

## 5. Arquitectura
`data/raw` → script ETL (`etl/`) → SQL Server (`stg` → `dim`/`fact` → `mart`) → Power BI (`dashboards/`) → informe y demo.

## 6. Fases

| Fase | Actividades | Entregable | Criterio de aceptación |
|---|---|---|---|
| 0. Setup | Crear entorno, docker-compose SQL Server, credenciales locales, estructura de carpetas | Repo inicializado y SQL Server operativo | `docker compose up` levanta la base y conecta Python |
| 1. Fuentes y perfilado | Descargar datos, documentar variables, revisar granularidad y nulos | `docs/fuentes.md` + scripts de descarga | Datos crudos reproducibles y con fecha |
| 2. Modelo y ETL | Diseñar modelo estrella, crear DDL, cargar staging y dimensiones/hechos | `sql/ddl/*.sql`, `etl/*.py` | Tablas creadas y carga completa sin errores |
| 3. Validación | Reconciliar totales contra fuente, tests de nulos/duplicados/llaves | `sql/queries/validaciones.sql` + reporte | 0 diferencias relevantes sin explicar |
| 4. Power BI | Modelo de datos, medidas DAX, página ejecutiva, detalle, filtros/RLS básica | `.pbix` + capturas/PDF | 5+ KPIs, 3 páginas, filtros funcionales |
| 5. Cierre | README, informe de 2 páginas, demo y publicación | `reports/informe.md`, video/capturas | Repo limpio, reproducible y presentable |

## 7. Cronograma sugerido (3 semanas, ~18–24 h)
- **Semana 1:** setup, descarga, perfilado, diseño del modelo y DDL.
- **Semana 2:** ETL completo, validaciones y vistas/marts.
- **Semana 3:** Power BI, informe, README, demo y publicación.

## 8. Entregables finales
- Repo con `docker-compose.yml`, DDL, ETL y consultas de validación.
- Archivo Power BI `.pbix` y capturas/PDF.
- Informe de hallazgos (2 páginas) y README con instrucciones.
- Publicación en LinkedIn/GitHub con 3 hallazgos concretos.

## 9. Métricas de éxito
- Totales del dashboard reconciliados con la fuente.
- Proceso de refresco documentado y repetible.
- Al menos 6 KPIs y 2 niveles de detalle (entidad/producto/periodo).
- Repo entendible por un reclutador técnico en <10 minutos.

## 10. Riesgos y mitigación
- **Cambios en formato/fuentes:** versionar fechas de descarga y validar columnas al inicio.
- **Falta de datos granulares:** usar el nivel más desagregado disponible y documentar limitaciones.
- **Poco tiempo:** priorizar 3 KPIs, 1 página ejecutiva y 1 detalle; luego ampliar.

## 11. Cómo presentarlo en el CV
- "Construí un pipeline ETL en SQL Server y un dashboard en Power BI para monitorear cartera y mora del sistema financiero peruano (datos SBS/BCRP)."
- "Modelé un esquema estrella, definí medidas DAX y automaticé la actualización de indicadores por tipo de entidad y periodo."

## 12. Primeros pasos inmediatos
- [ ] Crear `docker-compose.yml` con SQL Server.
- [ ] Descargar primer corte de datos y documentar variables.
- [ ] Crear DDL de staging.
- [ ] Diseñar boceto de las 3 páginas del dashboard.

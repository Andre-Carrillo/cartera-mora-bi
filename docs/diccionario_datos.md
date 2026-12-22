# Diccionario de datos — esquema `dw`

## `dw.dim_periodo`
| Columna | Tipo | Descripción |
|---|---|---|
| `periodo_id` | INT PK | Periodo en formato `YYYYMM` (ej. 202610) |
| `fecha` | DATE | Último día del mes del periodo |
| `anio` | SMALLINT | Año |
| `mes` | TINYINT | Mes (1–12) |
| `nombre_mes` | NVARCHAR(20) | Nombre del mes en español |
| `trimestre` | TINYINT | Trimestre (1–4) |

## `dw.dim_entidad`
| Columna | Tipo | Descripción |
|---|---|---|
| `entidad_id` | INT PK identidad | Identificador de entidad |
| `nombre` | NVARCHAR(150) UNIQUE | Nombre normalizado del banco o sistema |
| `es_sistema` | BIT | `1` para `Sistema (Total Banca Múltiple)` |

## `dw.dim_tipo_credito`
| Columna | Tipo | Descripción |
|---|---|---|
| `tipo_credito_id` | INT PK identidad | Identificador del tipo de crédito |
| `nivel` | VARCHAR(15) | `total`, `categoria`, `subcategoria`, `detalle` |
| `categoria` | NVARCHAR(100) | Categoría principal (ej. Créditos de consumo) |
| `subcategoria` | NVARCHAR(100) | Subcategoría dentro de la categoría |
| `detalle` | NVARCHAR(100) | Detalle de tercer nivel |
| `etiqueta` | NVARCHAR(250) UNIQUE | Ruta legible completa |

## `dw.fact_morosidad`
| Columna | Tipo | Descripción |
|---|---|---|
| `periodo_id` | INT FK | Periodo |
| `entidad_id` | INT FK | Banco/entidad |
| `tipo_credito_id` | INT FK | Tipo de crédito (nivel y jerarquía) |
| `tasa_morosidad_pct` | DECIMAL(12,6) | Tasa de morosidad reportada por SBS (%) |

**Nota:** para la mora global usar `dw.dim_tipo_credito.nivel = 'total'`. Para el desglose por producto usar `nivel = 'categoria'` o `'subcategoria'`. No sumar niveles distintos.

## `dw.fact_cartera`
| Columna | Tipo | Descripción |
|---|---|---|
| `periodo_id` | INT FK | Periodo |
| `entidad_id` | INT FK | Banco |
| `creditos_directos_miles` | DECIMAL(18,3) | Créditos directos (miles de S/) |
| `depositos_totales_miles` | DECIMAL(18,3) | Depósitos totales (miles de S/) |
| `patrimonio_miles` | DECIMAL(18,3) | Patrimonio (miles de S/) |
| `participacion_creditos_pct` | DECIMAL(9,4) | Participación reportada de créditos (%) |

## Vistas
- `dw.vw_mora_total_banco`: mora `nivel='total'` por entidad/periodo (incluye sistema).
- `dw.vw_mora_categoria`: mora `nivel='categoria'` por entidad/periodo.
- `dw.vw_cartera_banco`: cartera/depósitos/patrimonio por entidad/periodo.
- `dw.vw_banco_periodo`: une cartera y mora total solo para bancos (`es_sistema=0`).
- `dw.vw_mora_sistema_categoria`: mora por categoría solo del sistema.

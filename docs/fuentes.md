# Fuentes de datos

## SBS — Superintendencia de Banca, Seguros y AFP

Datos públicos descargados desde `intranet2.sbs.gob.pe/estadistica/financiera/` con el patrón:

```
https://intranet2.sbs.gob.pe/estadistica/financiera/{AAAA}/{Mes}/{CODIGO}-{mm}{AAAA}.XLS
```

| Código | Cuadro | Contenido | Uso en el proyecto |
|---|---|---|---|
| **B-2362** | Morosidad por tipo de crédito y modalidad por empresa bancaria | Tasa de morosidad (%) por banco y por categoría/subcategoría de crédito | `dw.fact_morosidad` vía `dw.dim_tipo_credito` |
| **B-2332** | Ranking de créditos, depósitos y patrimonio | Créditos directos, depósitos totales y patrimonio por banco (miles de S/) | `dw.fact_cartera` |

- **Cobertura descargada:** 2024-01 a 2026-10 (34 meses × 2 archivos = 68 archivos).
- **Manifiesto:** `data/raw/manifest_sbs.csv` guarda URL, archivo, estado, tamaño y SHA-256 por archivo.
- **Nota metodológica SBS:** los cuadros incluyen notas al pie por cambios regulatorios (p. ej., Resolución SBS N° 2368-2023 sobre clasificación de deudores). Esos cambios pueden afectar la comparabilidad de series de créditos empresariales; se recomienda leerlas al interpretar variaciones.

## Decisiones de normalización

- `B. de Crédito del Perú (con sucursales en el exterior)` y `B. de Crédito del Perú` → **B. de Crédito del Perú**.
- `Interbank (con sucursales en el exterior)` → **Interbank**.
- `B. BCI Perú` / `Banco BCI Perú` → **Banco BCI Perú**; `Banco Efectiva` / `B. Efectiva` → **B. Efectiva**.
- La columna `TOTAL BANCA MÚLTIPLE` de B-2362 se carga como entidad **Sistema (Total Banca Múltiple)** con `es_sistema = 1`.
- Las categorías de crédito se guardan en jerarquía `nivel` ∈ {`categoria`, `subcategoria`, `detalle`, `total`}; para KPIs de mora general se usa `nivel = 'total'`.

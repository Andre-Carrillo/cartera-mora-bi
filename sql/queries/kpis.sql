-- KPIs de negocio (último periodo = 202610)
SELECT TOP 10
    c.entidad,
    CAST(c.creditos_directos_miles / 1000.0 AS DECIMAL(18,1)) AS cartera_s_mm,
    CAST(c.participacion_creditos_pct AS DECIMAL(9,1)) AS participacion_pct,
    CAST(m.tasa_morosidad_pct AS DECIMAL(6,2)) AS mora_pct
FROM dw.vw_cartera_banco c
LEFT JOIN dw.vw_mora_total_banco m
  ON m.periodo_id = c.periodo_id AND m.entidad_id = c.entidad_id
WHERE c.periodo_id = 202610 AND c.es_sistema = 0
ORDER BY c.creditos_directos_miles DESC;

-- Mora del sistema por categoría en el último periodo
SELECT categoria, CAST(tasa_morosidad_pct AS DECIMAL(6,2)) AS mora_pct
FROM dw.vw_mora_sistema_categoria
WHERE periodo_id = 202610
ORDER BY tasa_morosidad_pct DESC;

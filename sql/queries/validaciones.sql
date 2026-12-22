-- Consultas de validación de carga y calidad
SELECT 'periodos' AS check_name, COUNT(*) AS valor FROM dw.dim_periodo
UNION ALL SELECT 'entidades', COUNT(*) FROM dw.dim_entidad
UNION ALL SELECT 'tipos_credito', COUNT(*) FROM dw.dim_tipo_credito
UNION ALL SELECT 'fact_morosidad', COUNT(*) FROM dw.fact_morosidad
UNION ALL SELECT 'fact_cartera', COUNT(*) FROM dw.fact_cartera;

-- Duplicados en hechos
SELECT periodo_id, entidad_id, tipo_credito_id, COUNT(*) AS n
FROM dw.fact_morosidad
GROUP BY periodo_id, entidad_id, tipo_credito_id
HAVING COUNT(*) > 1;

-- Cobertura por periodo
SELECT p.periodo_id, COUNT(DISTINCT f.entidad_id) AS entidades_mora,
       (SELECT COUNT(DISTINCT entidad_id) FROM dw.fact_cartera c WHERE c.periodo_id = p.periodo_id) AS entidades_cartera
FROM dw.dim_periodo p
LEFT JOIN dw.fact_morosidad f ON f.periodo_id = p.periodo_id
GROUP BY p.periodo_id
ORDER BY p.periodo_id;

-- Mora del sistema: último periodo
SELECT TOP 5 p.periodo_id, e.nombre, f.tasa_morosidad_pct
FROM dw.fact_morosidad f
JOIN dw.dim_periodo p ON p.periodo_id = f.periodo_id
JOIN dw.dim_entidad e ON e.entidad_id = f.entidad_id
JOIN dw.dim_tipo_credito t ON t.tipo_credito_id = f.tipo_credito_id
WHERE t.nivel = 'total' AND e.es_sistema = 1
ORDER BY p.periodo_id DESC;

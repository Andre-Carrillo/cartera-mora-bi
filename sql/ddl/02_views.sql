-- Vistas de consumo para BI y validación
CREATE OR ALTER VIEW dw.vw_mora_total_banco AS
SELECT p.periodo_id, p.fecha, p.anio, p.mes, p.nombre_mes, p.trimestre,
       e.entidad_id, e.nombre AS entidad, e.es_sistema,
       f.tasa_morosidad_pct
FROM dw.fact_morosidad f
JOIN dw.dim_periodo p ON p.periodo_id = f.periodo_id
JOIN dw.dim_entidad e ON e.entidad_id = f.entidad_id
JOIN dw.dim_tipo_credito t ON t.tipo_credito_id = f.tipo_credito_id
WHERE t.nivel = 'total';
GO

CREATE OR ALTER VIEW dw.vw_mora_categoria AS
SELECT p.periodo_id, p.fecha, p.anio, p.mes, p.nombre_mes,
       e.entidad_id, e.nombre AS entidad, e.es_sistema,
       t.categoria, f.tasa_morosidad_pct
FROM dw.fact_morosidad f
JOIN dw.dim_periodo p ON p.periodo_id = f.periodo_id
JOIN dw.dim_entidad e ON e.entidad_id = f.entidad_id
JOIN dw.dim_tipo_credito t ON t.tipo_credito_id = f.tipo_credito_id
WHERE t.nivel = 'categoria';
GO

CREATE OR ALTER VIEW dw.vw_cartera_banco AS
SELECT p.periodo_id, p.fecha, p.anio, p.mes, p.nombre_mes, p.trimestre,
       e.entidad_id, e.nombre AS entidad, e.es_sistema,
       f.creditos_directos_miles, f.depositos_totales_miles,
       f.patrimonio_miles, f.participacion_creditos_pct
FROM dw.fact_cartera f
JOIN dw.dim_periodo p ON p.periodo_id = f.periodo_id
JOIN dw.dim_entidad e ON e.entidad_id = f.entidad_id;
GO

CREATE OR ALTER VIEW dw.vw_banco_periodo AS
SELECT c.periodo_id, c.fecha, c.anio, c.mes, c.nombre_mes, c.trimestre,
       c.entidad_id, c.entidad,
       c.creditos_directos_miles, c.depositos_totales_miles,
       c.patrimonio_miles, c.participacion_creditos_pct,
       m.tasa_morosidad_pct
FROM dw.vw_cartera_banco c
LEFT JOIN dw.vw_mora_total_banco m
  ON m.periodo_id = c.periodo_id AND m.entidad_id = c.entidad_id
WHERE c.es_sistema = 0;
GO

CREATE OR ALTER VIEW dw.vw_mora_sistema_categoria AS
SELECT periodo_id, fecha, anio, mes, nombre_mes,
       categoria, tasa_morosidad_pct
FROM dw.vw_mora_categoria
WHERE es_sistema = 1;
GO

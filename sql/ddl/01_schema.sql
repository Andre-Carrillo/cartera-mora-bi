-- Esquema estrella para el dashboard de cartera y mora (datos SBS)
IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'dw')
    EXEC('CREATE SCHEMA dw');
GO

IF OBJECT_ID('dw.dim_periodo', 'U') IS NULL
CREATE TABLE dw.dim_periodo (
    periodo_id   INT          NOT NULL PRIMARY KEY,      -- YYYYMM
    fecha        DATE         NOT NULL,
    anio         SMALLINT     NOT NULL,
    mes          TINYINT      NOT NULL,
    nombre_mes   NVARCHAR(20) NOT NULL,
    trimestre    TINYINT      NOT NULL
);
GO

IF OBJECT_ID('dw.dim_entidad', 'U') IS NULL
CREATE TABLE dw.dim_entidad (
    entidad_id   INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    nombre       NVARCHAR(150) NOT NULL UNIQUE,
    es_sistema   BIT NOT NULL DEFAULT 0
);
GO

IF OBJECT_ID('dw.dim_tipo_credito', 'U') IS NULL
CREATE TABLE dw.dim_tipo_credito (
    tipo_credito_id INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    nivel           VARCHAR(15)  NOT NULL,   -- categoria | subcategoria | detalle | total
    categoria       NVARCHAR(100) NULL,
    subcategoria    NVARCHAR(100) NULL,
    detalle         NVARCHAR(100) NULL,
    etiqueta        NVARCHAR(250) NOT NULL UNIQUE
);
GO

IF OBJECT_ID('dw.fact_morosidad', 'U') IS NULL
CREATE TABLE dw.fact_morosidad (
    periodo_id        INT NOT NULL,
    entidad_id        INT NOT NULL,
    tipo_credito_id   INT NOT NULL,
    tasa_morosidad_pct DECIMAL(12,6) NULL,
    CONSTRAINT pk_fact_morosidad PRIMARY KEY (periodo_id, entidad_id, tipo_credito_id),
    CONSTRAINT fk_mora_periodo FOREIGN KEY (periodo_id) REFERENCES dw.dim_periodo(periodo_id),
    CONSTRAINT fk_mora_entidad FOREIGN KEY (entidad_id) REFERENCES dw.dim_entidad(entidad_id),
    CONSTRAINT fk_mora_tipo FOREIGN KEY (tipo_credito_id) REFERENCES dw.dim_tipo_credito(tipo_credito_id)
);
GO

IF OBJECT_ID('dw.fact_cartera', 'U') IS NULL
CREATE TABLE dw.fact_cartera (
    periodo_id                 INT NOT NULL,
    entidad_id                 INT NOT NULL,
    creditos_directos_miles     DECIMAL(18,3) NULL,
    depositos_totales_miles     DECIMAL(18,3) NULL,
    patrimonio_miles            DECIMAL(18,3) NULL,
    participacion_creditos_pct  DECIMAL(9,4) NULL,
    CONSTRAINT pk_fact_cartera PRIMARY KEY (periodo_id, entidad_id),
    CONSTRAINT fk_cartera_periodo FOREIGN KEY (periodo_id) REFERENCES dw.dim_periodo(periodo_id),
    CONSTRAINT fk_cartera_entidad FOREIGN KEY (entidad_id) REFERENCES dw.dim_entidad(entidad_id)
);
GO

IF OBJECT_ID('dw.etl_log', 'U') IS NULL
CREATE TABLE dw.etl_log (
    run_id        INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    ejecutado_en  DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    archivos_mora INT NULL,
    archivos_cartera INT NULL,
    filas_mora    INT NULL,
    filas_cartera INT NULL,
    periodos      INT NULL,
    estado        NVARCHAR(20) NOT NULL
);
GO

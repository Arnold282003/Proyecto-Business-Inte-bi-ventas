-- ============================================================================
-- NovaMarket - Esquema en estrella (PostgreSQL 12 o superior)
-- ATENCIÓN: borra y vuelve a crear los esquemas stg y dw de la base actual.
-- ============================================================================
DROP SCHEMA IF EXISTS stg CASCADE;
DROP SCHEMA IF EXISTS dw CASCADE;
CREATE SCHEMA stg;
CREATE SCHEMA dw;

-- ---------------------------------------------------------------- Dimensiones
CREATE TABLE dw.dim_fecha (
    fecha            DATE     PRIMARY KEY,
    fecha_key        INTEGER  NOT NULL UNIQUE,
    anio             SMALLINT NOT NULL,
    trimestre        SMALLINT NOT NULL CHECK (trimestre BETWEEN 1 AND 4),
    nombre_trimestre TEXT     NOT NULL,
    mes              SMALLINT NOT NULL CHECK (mes BETWEEN 1 AND 12),
    nombre_mes       TEXT     NOT NULL,
    mes_corto        TEXT     NOT NULL,
    anio_mes         TEXT     NOT NULL,
    semana_iso       SMALLINT NOT NULL,
    dia              SMALLINT NOT NULL,
    dia_semana       SMALLINT NOT NULL CHECK (dia_semana BETWEEN 1 AND 7),
    nombre_dia       TEXT     NOT NULL,
    es_fin_semana    SMALLINT NOT NULL CHECK (es_fin_semana IN (0, 1))
);

CREATE TABLE dw.dim_cliente (
    cliente_id      TEXT PRIMARY KEY,
    nombre          TEXT NOT NULL,
    email           TEXT,
    segmento        TEXT NOT NULL,
    ciudad          TEXT NOT NULL,
    region          TEXT NOT NULL,
    fecha_alta      DATE NOT NULL,
    canal_captacion TEXT NOT NULL
);

CREATE TABLE dw.dim_producto (
    producto_id    TEXT PRIMARY KEY,
    nombre         TEXT NOT NULL,
    categoria      TEXT NOT NULL,
    subcategoria   TEXT NOT NULL,
    marca          TEXT NOT NULL,
    precio_lista   NUMERIC(10,2) NOT NULL CHECK (precio_lista > 0),
    costo_estandar NUMERIC(10,2) NOT NULL CHECK (costo_estandar > 0)
);

CREATE TABLE dw.dim_tienda (
    tienda_id        TEXT PRIMARY KEY,
    nombre           TEXT NOT NULL,
    ciudad           TEXT NOT NULL,
    region           TEXT NOT NULL,
    canal            TEXT NOT NULL CHECK (canal IN ('Tienda física', 'Online')),
    fecha_apertura   DATE NOT NULL,
    metros_cuadrados INTEGER
);

-- --------------------------------------------------------------------- Hechos
-- Grano: una línea de pedido (un producto dentro de un pedido)
CREATE TABLE dw.fact_ventas (
    venta_id        INTEGER       PRIMARY KEY,
    pedido_id       TEXT          NOT NULL,
    fecha           DATE          NOT NULL REFERENCES dw.dim_fecha (fecha),
    cliente_id      TEXT          NOT NULL REFERENCES dw.dim_cliente (cliente_id),
    producto_id     TEXT          NOT NULL REFERENCES dw.dim_producto (producto_id),
    tienda_id       TEXT          NOT NULL REFERENCES dw.dim_tienda (tienda_id),
    cantidad        INTEGER       NOT NULL CHECK (cantidad > 0),
    precio_unitario NUMERIC(10,2) NOT NULL CHECK (precio_unitario > 0),
    descuento_pct   NUMERIC(5,4)  NOT NULL CHECK (descuento_pct BETWEEN 0 AND 0.9),
    costo_unitario  NUMERIC(10,2) NOT NULL CHECK (costo_unitario > 0),
    venta_bruta     NUMERIC(12,2) NOT NULL,
    descuento_monto NUMERIC(12,2) NOT NULL,
    venta_neta      NUMERIC(12,2) NOT NULL,
    costo_total     NUMERIC(12,2) NOT NULL,
    margen          NUMERIC(12,2) NOT NULL,
    costo_imputado  SMALLINT      NOT NULL CHECK (costo_imputado IN (0, 1))
);

-- ------------------------------------------------------------ Staging (texto)
CREATE TABLE stg.fecha (
    fecha TEXT, fecha_key TEXT, anio TEXT, trimestre TEXT, nombre_trimestre TEXT, mes TEXT,
    nombre_mes TEXT, mes_corto TEXT, anio_mes TEXT, semana_iso TEXT, dia TEXT, dia_semana TEXT,
    nombre_dia TEXT, es_fin_semana TEXT);
CREATE TABLE stg.cliente (
    cliente_id TEXT, nombre TEXT, email TEXT, segmento TEXT, ciudad TEXT, region TEXT,
    fecha_alta TEXT, canal_captacion TEXT);
CREATE TABLE stg.producto (
    producto_id TEXT, nombre TEXT, categoria TEXT, subcategoria TEXT, marca TEXT,
    precio_lista TEXT, costo_estandar TEXT);
CREATE TABLE stg.tienda (
    tienda_id TEXT, nombre TEXT, ciudad TEXT, region TEXT, canal TEXT, fecha_apertura TEXT,
    metros_cuadrados TEXT);
CREATE TABLE stg.ventas (
    venta_id TEXT, pedido_id TEXT, fecha TEXT, cliente_id TEXT, producto_id TEXT, tienda_id TEXT,
    cantidad TEXT, precio_unitario TEXT, descuento_pct TEXT, costo_unitario TEXT, venta_bruta TEXT,
    descuento_monto TEXT, venta_neta TEXT, costo_total TEXT, margen TEXT, costo_imputado TEXT);

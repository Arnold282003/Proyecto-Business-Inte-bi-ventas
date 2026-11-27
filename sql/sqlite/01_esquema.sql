-- ============================================================================
-- NovaMarket - Esquema en estrella (SQLite 3.25 o superior)
-- ============================================================================
PRAGMA foreign_keys = ON;

DROP VIEW IF EXISTS vw_tienda_mensual;
DROP VIEW IF EXISTS vw_cliente_resumen;
DROP VIEW IF EXISTS vw_producto_rendimiento;
DROP VIEW IF EXISTS vw_kpi_mensual;
DROP VIEW IF EXISTS vw_ventas_detalle;
DROP TABLE IF EXISTS fact_ventas;
DROP TABLE IF EXISTS dim_fecha;
DROP TABLE IF EXISTS dim_cliente;
DROP TABLE IF EXISTS dim_producto;
DROP TABLE IF EXISTS dim_tienda;
DROP TABLE IF EXISTS stg_fecha;
DROP TABLE IF EXISTS stg_cliente;
DROP TABLE IF EXISTS stg_producto;
DROP TABLE IF EXISTS stg_tienda;
DROP TABLE IF EXISTS stg_ventas;

-- ---------------------------------------------------------------- Dimensiones
CREATE TABLE dim_fecha (
    fecha            TEXT    PRIMARY KEY,          -- AAAA-MM-DD
    fecha_key        INTEGER NOT NULL UNIQUE,      -- AAAAMMDD
    anio             INTEGER NOT NULL,
    trimestre        INTEGER NOT NULL CHECK (trimestre BETWEEN 1 AND 4),
    nombre_trimestre TEXT    NOT NULL,
    mes              INTEGER NOT NULL CHECK (mes BETWEEN 1 AND 12),
    nombre_mes       TEXT    NOT NULL,
    mes_corto        TEXT    NOT NULL,
    anio_mes         TEXT    NOT NULL,
    semana_iso       INTEGER NOT NULL,
    dia              INTEGER NOT NULL,
    dia_semana       INTEGER NOT NULL CHECK (dia_semana BETWEEN 1 AND 7),
    nombre_dia       TEXT    NOT NULL,
    es_fin_semana    INTEGER NOT NULL CHECK (es_fin_semana IN (0, 1))
);

CREATE TABLE dim_cliente (
    cliente_id      TEXT PRIMARY KEY,
    nombre          TEXT NOT NULL,
    email           TEXT,
    segmento        TEXT NOT NULL,
    ciudad          TEXT NOT NULL,
    region          TEXT NOT NULL,
    fecha_alta      TEXT NOT NULL,
    canal_captacion TEXT NOT NULL
);

CREATE TABLE dim_producto (
    producto_id    TEXT PRIMARY KEY,
    nombre         TEXT NOT NULL,
    categoria      TEXT NOT NULL,
    subcategoria   TEXT NOT NULL,
    marca          TEXT NOT NULL,
    precio_lista   REAL NOT NULL CHECK (precio_lista > 0),
    costo_estandar REAL NOT NULL CHECK (costo_estandar > 0)
);

CREATE TABLE dim_tienda (
    tienda_id       TEXT PRIMARY KEY,
    nombre          TEXT NOT NULL,
    ciudad          TEXT NOT NULL,
    region          TEXT NOT NULL,
    canal           TEXT NOT NULL CHECK (canal IN ('Tienda física', 'Online')),
    fecha_apertura  TEXT NOT NULL,
    metros_cuadrados INTEGER
);

-- --------------------------------------------------------------------- Hechos
-- Grano: una línea de pedido (un producto dentro de un pedido)
CREATE TABLE fact_ventas (
    venta_id        INTEGER PRIMARY KEY,
    pedido_id       TEXT    NOT NULL,
    fecha           TEXT    NOT NULL REFERENCES dim_fecha (fecha),
    cliente_id      TEXT    NOT NULL REFERENCES dim_cliente (cliente_id),
    producto_id     TEXT    NOT NULL REFERENCES dim_producto (producto_id),
    tienda_id       TEXT    NOT NULL REFERENCES dim_tienda (tienda_id),
    cantidad        INTEGER NOT NULL CHECK (cantidad > 0),
    precio_unitario REAL    NOT NULL CHECK (precio_unitario > 0),
    descuento_pct   REAL    NOT NULL CHECK (descuento_pct BETWEEN 0 AND 0.9),
    costo_unitario  REAL    NOT NULL CHECK (costo_unitario > 0),
    venta_bruta     REAL    NOT NULL,
    descuento_monto REAL    NOT NULL,
    venta_neta      REAL    NOT NULL,
    costo_total     REAL    NOT NULL,
    margen          REAL    NOT NULL,
    costo_imputado  INTEGER NOT NULL CHECK (costo_imputado IN (0, 1))
);

-- ------------------------------------------------------------ Staging (texto)
CREATE TABLE stg_fecha    (fecha, fecha_key, anio, trimestre, nombre_trimestre, mes, nombre_mes, mes_corto,
                           anio_mes, semana_iso, dia, dia_semana, nombre_dia, es_fin_semana);
CREATE TABLE stg_cliente  (cliente_id, nombre, email, segmento, ciudad, region, fecha_alta, canal_captacion);
CREATE TABLE stg_producto (producto_id, nombre, categoria, subcategoria, marca, precio_lista, costo_estandar);
CREATE TABLE stg_tienda   (tienda_id, nombre, ciudad, region, canal, fecha_apertura, metros_cuadrados);
CREATE TABLE stg_ventas   (venta_id, pedido_id, fecha, cliente_id, producto_id, tienda_id, cantidad,
                           precio_unitario, descuento_pct, costo_unitario, venta_bruta, descuento_monto,
                           venta_neta, costo_total, margen, costo_imputado);

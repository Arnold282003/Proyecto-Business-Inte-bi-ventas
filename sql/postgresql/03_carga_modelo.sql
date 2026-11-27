-- ============================================================================
-- Carga del modelo en estrella desde staging (primero dimensiones, luego hechos)
-- ============================================================================
INSERT INTO dw.dim_fecha
SELECT fecha::date, fecha_key::int, anio::smallint, trimestre::smallint, nombre_trimestre,
       mes::smallint, nombre_mes, mes_corto, anio_mes, semana_iso::smallint, dia::smallint,
       dia_semana::smallint, nombre_dia, es_fin_semana::smallint
FROM stg.fecha;

INSERT INTO dw.dim_cliente
SELECT cliente_id, nombre, NULLIF(email, ''), segmento, ciudad, region, fecha_alta::date, canal_captacion
FROM stg.cliente;

INSERT INTO dw.dim_producto
SELECT producto_id, nombre, categoria, subcategoria, marca, precio_lista::numeric, costo_estandar::numeric
FROM stg.producto;

INSERT INTO dw.dim_tienda
SELECT tienda_id, nombre, ciudad, region, canal, fecha_apertura::date, NULLIF(metros_cuadrados, '')::int
FROM stg.tienda;

INSERT INTO dw.fact_ventas
SELECT venta_id::int, pedido_id, fecha::date, cliente_id, producto_id, tienda_id, cantidad::int,
       precio_unitario::numeric, descuento_pct::numeric, costo_unitario::numeric, venta_bruta::numeric,
       descuento_monto::numeric, venta_neta::numeric, costo_total::numeric, margen::numeric,
       costo_imputado::smallint
FROM stg.ventas;

-- Índices para las uniones y filtros más frecuentes
CREATE INDEX ix_fact_fecha    ON dw.fact_ventas (fecha);
CREATE INDEX ix_fact_cliente  ON dw.fact_ventas (cliente_id);
CREATE INDEX ix_fact_producto ON dw.fact_ventas (producto_id);
CREATE INDEX ix_fact_tienda   ON dw.fact_ventas (tienda_id);
CREATE INDEX ix_fact_pedido   ON dw.fact_ventas (pedido_id);

DROP SCHEMA stg CASCADE;
ANALYZE dw.fact_ventas;

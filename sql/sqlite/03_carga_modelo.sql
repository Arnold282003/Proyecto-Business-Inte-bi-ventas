-- ============================================================================
-- Carga del modelo en estrella desde staging (primero dimensiones, luego hechos)
-- ============================================================================
INSERT INTO dim_fecha
SELECT fecha, CAST(fecha_key AS INTEGER), CAST(anio AS INTEGER), CAST(trimestre AS INTEGER),
       nombre_trimestre, CAST(mes AS INTEGER), nombre_mes, mes_corto, anio_mes,
       CAST(semana_iso AS INTEGER), CAST(dia AS INTEGER), CAST(dia_semana AS INTEGER),
       nombre_dia, CAST(es_fin_semana AS INTEGER)
FROM stg_fecha;

INSERT INTO dim_cliente
SELECT cliente_id, nombre, NULLIF(email, ''), segmento, ciudad, region, fecha_alta, canal_captacion
FROM stg_cliente;

INSERT INTO dim_producto
SELECT producto_id, nombre, categoria, subcategoria, marca,
       CAST(precio_lista AS REAL), CAST(costo_estandar AS REAL)
FROM stg_producto;

INSERT INTO dim_tienda
SELECT tienda_id, nombre, ciudad, region, canal, fecha_apertura,
       CAST(NULLIF(metros_cuadrados, '') AS INTEGER)
FROM stg_tienda;

INSERT INTO fact_ventas
SELECT CAST(venta_id AS INTEGER), pedido_id, fecha, cliente_id, producto_id, tienda_id,
       CAST(cantidad AS INTEGER), CAST(precio_unitario AS REAL), CAST(descuento_pct AS REAL),
       CAST(costo_unitario AS REAL), CAST(venta_bruta AS REAL), CAST(descuento_monto AS REAL),
       CAST(venta_neta AS REAL), CAST(costo_total AS REAL), CAST(margen AS REAL),
       CAST(costo_imputado AS INTEGER)
FROM stg_ventas;

-- Índices para las uniones y filtros más frecuentes
CREATE INDEX ix_fact_fecha    ON fact_ventas (fecha);
CREATE INDEX ix_fact_cliente  ON fact_ventas (cliente_id);
CREATE INDEX ix_fact_producto ON fact_ventas (producto_id);
CREATE INDEX ix_fact_tienda   ON fact_ventas (tienda_id);
CREATE INDEX ix_fact_pedido   ON fact_ventas (pedido_id);

DROP TABLE stg_fecha;
DROP TABLE stg_cliente;
DROP TABLE stg_producto;
DROP TABLE stg_tienda;
DROP TABLE stg_ventas;

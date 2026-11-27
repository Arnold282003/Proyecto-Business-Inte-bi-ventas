-- ============================================================================
-- Vistas de análisis (PostgreSQL)
-- ============================================================================
SET search_path TO dw;

CREATE VIEW vw_ventas_detalle AS
SELECT v.venta_id, v.pedido_id, v.fecha, f.anio, f.mes, f.anio_mes, f.nombre_mes,
       v.cliente_id, c.nombre AS cliente, c.segmento,
       v.producto_id, p.nombre AS producto, p.categoria, p.subcategoria, p.marca,
       v.tienda_id, t.nombre AS tienda, t.region, t.canal,
       v.cantidad, v.precio_unitario, v.descuento_pct, v.venta_bruta, v.descuento_monto,
       v.venta_neta, v.costo_total, v.margen
FROM fact_ventas v
JOIN dim_fecha    f ON f.fecha = v.fecha
JOIN dim_cliente  c ON c.cliente_id = v.cliente_id
JOIN dim_producto p ON p.producto_id = v.producto_id
JOIN dim_tienda   t ON t.tienda_id = v.tienda_id;

CREATE VIEW vw_kpi_mensual AS
SELECT anio, mes, anio_mes,
       ROUND(SUM(venta_neta), 2)                              AS ventas_netas,
       ROUND(SUM(margen), 2)                                  AS margen,
       ROUND(100.0 * SUM(margen) / SUM(venta_neta), 2)        AS margen_pct,
       ROUND(100.0 * SUM(descuento_monto) / SUM(venta_bruta), 2) AS descuento_pct,
       SUM(cantidad)                                          AS unidades,
       COUNT(DISTINCT pedido_id)                              AS pedidos,
       COUNT(DISTINCT cliente_id)                             AS clientes_activos,
       ROUND(SUM(venta_neta) / COUNT(DISTINCT pedido_id), 2)  AS ticket_promedio
FROM vw_ventas_detalle
GROUP BY anio, mes, anio_mes;

CREATE VIEW vw_producto_rendimiento AS
SELECT producto_id, producto, categoria, subcategoria, marca,
       SUM(cantidad)                                   AS unidades,
       ROUND(SUM(venta_neta), 2)                       AS ventas_netas,
       ROUND(SUM(margen), 2)                           AS margen,
       ROUND(100.0 * SUM(margen) / SUM(venta_neta), 2) AS margen_pct
FROM vw_ventas_detalle
GROUP BY producto_id, producto, categoria, subcategoria, marca;

CREATE VIEW vw_cliente_resumen AS
SELECT v.cliente_id, c.nombre, c.segmento, c.region,
       MIN(v.fecha)                  AS primera_compra,
       MAX(v.fecha)                  AS ultima_compra,
       COUNT(DISTINCT v.pedido_id)   AS pedidos,
       ROUND(SUM(v.venta_neta), 2)   AS ventas_netas,
       ROUND(SUM(v.margen), 2)       AS margen
FROM fact_ventas v
JOIN dim_cliente c ON c.cliente_id = v.cliente_id
GROUP BY v.cliente_id, c.nombre, c.segmento, c.region;

CREATE VIEW vw_tienda_mensual AS
SELECT anio, anio_mes, tienda_id, tienda, region, canal,
       ROUND(SUM(venta_neta), 2)  AS ventas_netas,
       ROUND(SUM(margen), 2)      AS margen,
       COUNT(DISTINCT pedido_id)  AS pedidos
FROM vw_ventas_detalle
GROUP BY anio, anio_mes, tienda_id, tienda, region, canal;

-- ============================================================================
-- Consultas de análisis (SQLite)
-- Cada bloque empieza con "-- @consulta <nombre>"; run_sqlite.py usa esa marca.
-- Los porcentajes se expresan de 0 a 100.
-- ============================================================================

-- @consulta q01_kpis_anuales
-- KPIs por año y crecimiento interanual (CTE + LAG)
WITH anual AS (
    SELECT anio,
           SUM(venta_neta)            AS ventas,
           SUM(margen)                AS margen,
           COUNT(DISTINCT pedido_id)  AS pedidos,
           COUNT(DISTINCT cliente_id) AS clientes
    FROM vw_ventas_detalle
    GROUP BY anio
)
SELECT anio,
       ROUND(ventas, 2)                    AS ventas_netas,
       ROUND(margen, 2)                    AS margen,
       ROUND(100.0 * margen / ventas, 2)   AS margen_pct,
       pedidos,
       clientes                            AS clientes_activos,
       ROUND(ventas / pedidos, 2)          AS ticket_promedio,
       ROUND(100.0 * (ventas / LAG(ventas) OVER (ORDER BY anio) - 1), 2) AS crec_ventas_pct,
       ROUND(100.0 * (margen / LAG(margen) OVER (ORDER BY anio) - 1), 2) AS crec_margen_pct
FROM anual
ORDER BY anio;

-- @consulta q02_tendencia_mensual
-- Acumulado del año (YTD), media móvil de 3 meses y comparación con el mismo mes del año anterior
SELECT anio_mes,
       ventas_netas,
       ROUND(SUM(ventas_netas) OVER (PARTITION BY anio ORDER BY mes
             ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW), 2)       AS ventas_ytd,
       CASE WHEN COUNT(*) OVER (ORDER BY anio_mes ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) = 3
            THEN ROUND(AVG(ventas_netas) OVER (ORDER BY anio_mes
                       ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) END AS media_movil_3m,
       LAG(ventas_netas, 12) OVER (ORDER BY anio_mes)                    AS ventas_mismo_mes_aa,
       ROUND(100.0 * (ventas_netas / LAG(ventas_netas, 12) OVER (ORDER BY anio_mes) - 1), 2)
                                                                         AS crec_yoy_pct
FROM vw_kpi_mensual
ORDER BY anio_mes;

-- @consulta q03_top10_productos
-- Top 10 productos por ventas netas
SELECT ROW_NUMBER() OVER (ORDER BY ventas_netas DESC, producto_id) AS posicion,
       producto_id, producto, categoria, ventas_netas, margen, margen_pct
FROM vw_producto_rendimiento
ORDER BY posicion
LIMIT 10;

-- @consulta q04_top3_por_categoria
-- Top 3 dentro de cada categoría (window function con PARTITION BY)
WITH ordenado AS (
    SELECT categoria, producto_id, producto, ventas_netas, margen_pct,
           ROW_NUMBER() OVER (PARTITION BY categoria ORDER BY ventas_netas DESC, producto_id) AS posicion,
           ROUND(100.0 * ventas_netas / SUM(ventas_netas) OVER (PARTITION BY categoria), 2)   AS pct_categoria
    FROM vw_producto_rendimiento
)
SELECT categoria, posicion, producto_id, producto, ventas_netas, pct_categoria, margen_pct
FROM ordenado
WHERE posicion <= 3
ORDER BY categoria, posicion;

-- @consulta q05_participacion_categoria_region
-- Participación de cada categoría dentro de su región y sobre el total
WITH base AS (
    SELECT region, categoria, SUM(venta_neta) AS ventas
    FROM vw_ventas_detalle
    GROUP BY region, categoria
)
SELECT region, categoria,
       ROUND(ventas, 2)                                                  AS ventas_netas,
       ROUND(100.0 * ventas / SUM(ventas) OVER (PARTITION BY region), 2) AS pct_en_region,
       ROUND(100.0 * ventas / SUM(ventas) OVER (), 2)                    AS pct_total
FROM base
ORDER BY region, ventas_netas DESC;

-- @consulta q06_pareto_clientes_deciles
-- Concentración de ventas: deciles de clientes ordenados por ventas
WITH deciles AS (
    SELECT cliente_id, ventas_netas,
           NTILE(10) OVER (ORDER BY ventas_netas DESC, cliente_id) AS decil
    FROM vw_cliente_resumen
),
resumen AS (
    SELECT decil, COUNT(*) AS clientes, SUM(ventas_netas) AS ventas
    FROM deciles
    GROUP BY decil
)
SELECT decil, clientes,
       ROUND(ventas, 2)                                                          AS ventas_netas,
       ROUND(100.0 * ventas / SUM(ventas) OVER (), 2)                            AS pct_ventas,
       ROUND(100.0 * SUM(ventas) OVER (ORDER BY decil) / SUM(ventas) OVER (), 2) AS pct_acumulado
FROM resumen
ORDER BY decil;

-- @consulta q07_rentabilidad_por_descuento
-- ¿A partir de qué descuento se destruye margen?
SELECT ROUND(100 * descuento_pct, 0)                                  AS descuento_pct,
       COUNT(*)                                                       AS lineas,
       ROUND(SUM(venta_neta), 2)                                      AS ventas_netas,
       ROUND(SUM(margen), 2)                                          AS margen,
       ROUND(100.0 * SUM(margen) / SUM(venta_neta), 2)                AS margen_pct,
       ROUND(100.0 * SUM(CASE WHEN margen < 0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS pct_lineas_con_perdida
FROM fact_ventas
GROUP BY ROUND(100 * descuento_pct, 0)
ORDER BY descuento_pct;

-- @consulta q08_ranking_tiendas
-- Ranking anual de tiendas y cambio de posición frente al año anterior
WITH anual AS (
    SELECT anio, tienda_id, tienda, region, canal, SUM(venta_neta) AS ventas
    FROM vw_ventas_detalle
    GROUP BY anio, tienda_id, tienda, region, canal
),
rankeado AS (
    SELECT *, RANK() OVER (PARTITION BY anio ORDER BY ventas DESC) AS posicion
    FROM anual
)
SELECT anio, posicion, tienda_id, tienda, region, canal,
       ROUND(ventas, 2) AS ventas_netas,
       LAG(posicion) OVER (PARTITION BY tienda_id ORDER BY anio) - posicion AS puestos_ganados
FROM rankeado
ORDER BY anio, posicion;

-- @consulta q09_cohortes_retencion
-- Retención por cohorte (mes de primera compra observada) durante los 12 meses siguientes.
-- Nota: la cohorte 2023-01 incluye clientes antiguos que ya compraban antes del periodo.
WITH compras AS (
    SELECT DISTINCT v.cliente_id, f.anio_mes, f.anio * 12 + f.mes AS indice_mes
    FROM fact_ventas v
    JOIN dim_fecha f ON f.fecha = v.fecha
),
primera AS (
    SELECT cliente_id, MIN(indice_mes) AS indice_inicio, MIN(anio_mes) AS cohorte
    FROM compras
    GROUP BY cliente_id
),
actividad AS (
    SELECT p.cohorte, c.indice_mes - p.indice_inicio AS mes_n, COUNT(*) AS clientes
    FROM compras c
    JOIN primera p ON p.cliente_id = c.cliente_id
    GROUP BY p.cohorte, c.indice_mes - p.indice_inicio
),
tamano AS (
    SELECT cohorte, clientes AS clientes_cohorte FROM actividad WHERE mes_n = 0
)
SELECT a.cohorte, a.mes_n, t.clientes_cohorte, a.clientes AS clientes_activos,
       ROUND(100.0 * a.clientes / t.clientes_cohorte, 2) AS retencion_pct
FROM actividad a
JOIN tamano t ON t.cohorte = a.cohorte
WHERE a.mes_n <= 12
ORDER BY a.cohorte, a.mes_n;

-- @consulta q10_rfm_segmentos
-- Segmentación RFM al cierre de los datos (misma regla que python/modelo_rfm.py)
WITH corte AS (
    SELECT MAX(fecha) AS fecha_corte FROM fact_ventas
),
base AS (
    SELECT cliente_id,
           MAX(fecha)                  AS ultima_compra,
           COUNT(DISTINCT pedido_id)   AS frecuencia,
           ROUND(SUM(venta_neta), 2)   AS monetario
    FROM fact_ventas
    GROUP BY cliente_id
),
puntos AS (
    SELECT cliente_id, frecuencia, monetario,
           CAST(julianday((SELECT fecha_corte FROM corte)) - julianday(ultima_compra) AS INTEGER) AS recencia_dias,
           NTILE(5) OVER (ORDER BY ultima_compra, monetario, cliente_id) AS r,
           NTILE(5) OVER (ORDER BY frecuencia, monetario, cliente_id)    AS f,
           NTILE(5) OVER (ORDER BY monetario, cliente_id)                AS m
    FROM base
),
segmentado AS (
    SELECT *,
           CASE
               WHEN r >= 4 AND f >= 4 THEN 'Campeones'
               WHEN r >= 3 AND f >= 3 THEN 'Leales'
               WHEN r >= 4            THEN 'Recientes'
               WHEN r = 3             THEN 'Necesitan atención'
               WHEN f >= 3            THEN 'En riesgo'
               ELSE 'Hibernando'
           END AS segmento_rfm
    FROM puntos
)
SELECT segmento_rfm,
       COUNT(*)                                                  AS clientes,
       ROUND(AVG(recencia_dias), 1)                              AS recencia_media_dias,
       ROUND(AVG(frecuencia), 2)                                 AS pedidos_medios,
       ROUND(SUM(monetario), 2)                                  AS ventas_netas,
       ROUND(100.0 * SUM(monetario) / SUM(SUM(monetario)) OVER (), 2) AS pct_ventas
FROM segmentado
GROUP BY segmento_rfm
ORDER BY ventas_netas DESC;

-- @consulta q11_nuevos_vs_recurrentes
-- Clientes y ventas nuevas frente a recurrentes por mes
WITH primera AS (
    SELECT cliente_id, MIN(fecha) AS primera_fecha FROM fact_ventas GROUP BY cliente_id
),
marcado AS (
    SELECT v.anio_mes, v.cliente_id, v.venta_neta,
           CASE WHEN SUBSTR(p.primera_fecha, 1, 7) = v.anio_mes THEN 1 ELSE 0 END AS es_nuevo
    FROM vw_ventas_detalle v
    JOIN primera p ON p.cliente_id = v.cliente_id
)
SELECT anio_mes,
       COUNT(DISTINCT CASE WHEN es_nuevo = 1 THEN cliente_id END) AS clientes_nuevos,
       COUNT(DISTINCT CASE WHEN es_nuevo = 0 THEN cliente_id END) AS clientes_recurrentes,
       ROUND(SUM(CASE WHEN es_nuevo = 1 THEN venta_neta ELSE 0 END), 2) AS ventas_nuevos,
       ROUND(SUM(CASE WHEN es_nuevo = 0 THEN venta_neta ELSE 0 END), 2) AS ventas_recurrentes
FROM marcado
GROUP BY anio_mes
ORDER BY anio_mes;

-- @consulta q12_canasta_subcategorias
-- Pares de subcategorías que se compran en el mismo pedido (soporte y lift)
WITH canasta AS (
    SELECT DISTINCT v.pedido_id, p.subcategoria
    FROM fact_ventas v
    JOIN dim_producto p ON p.producto_id = v.producto_id
),
total AS (
    SELECT COUNT(DISTINCT pedido_id) AS pedidos FROM canasta
),
individual AS (
    SELECT subcategoria, COUNT(*) AS pedidos FROM canasta GROUP BY subcategoria
),
pares AS (
    SELECT a.subcategoria AS sub_a, b.subcategoria AS sub_b, COUNT(*) AS pedidos_juntos
    FROM canasta a
    JOIN canasta b ON a.pedido_id = b.pedido_id AND a.subcategoria < b.subcategoria
    GROUP BY a.subcategoria, b.subcategoria
)
SELECT p.sub_a, p.sub_b, p.pedidos_juntos,
       ROUND(100.0 * p.pedidos_juntos / t.pedidos, 2) AS soporte_pct,
       ROUND(1.0 * p.pedidos_juntos * t.pedidos / (ia.pedidos * ib.pedidos), 2) AS lift
FROM pares p
CROSS JOIN total t
JOIN individual ia ON ia.subcategoria = p.sub_a
JOIN individual ib ON ib.subcategoria = p.sub_b
ORDER BY p.pedidos_juntos DESC, p.sub_a, p.sub_b
LIMIT 15;

-- @consulta q13_mix_canal_anual
-- Evolución del peso de cada canal y su rentabilidad
WITH base AS (
    SELECT anio, canal, SUM(venta_neta) AS ventas, SUM(margen) AS margen
    FROM vw_ventas_detalle
    GROUP BY anio, canal
)
SELECT anio, canal,
       ROUND(ventas, 2)                                                AS ventas_netas,
       ROUND(100.0 * ventas / SUM(ventas) OVER (PARTITION BY anio), 2) AS pct_del_anio,
       ROUND(100.0 * margen / ventas, 2)                               AS margen_pct
FROM base
ORDER BY anio, canal;

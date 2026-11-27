# Reporte de calidad de datos

Generado por `python/run_etl.py`.

## Limpieza

| Métrica | Filas |
|---|---:|
| filas crudas clientes | 4,263 |
| filas crudas productos | 168 |
| filas crudas ventas | 81,718 |
| clientes duplicados eliminados | 63 |
| clientes sin email | 126 |
| clientes segmento homologado | 420 |
| clientes sin canal captacion | 105 |
| productos duplicados eliminados | 4 |
| productos categoria homologada | 29 |
| productos marca recuperada | 8 |
| tiendas canal homologado | 5 |
| ventas duplicadas eliminadas | 723 |
| rechazo fecha vacia | 35 |
| rechazo fecha invalida | 50 |
| rechazo fecha fuera de rango | 60 |
| rechazo cantidad no positiva | 210 |
| rechazo cantidad no entera | 0 |
| rechazo cliente inexistente | 110 |
| rechazo producto inexistente | 70 |
| rechazo tienda inexistente | 0 |
| rechazo precio faltante | 0 |
| rechazo precio atipico | 55 |
| rechazo descuento invalido | 0 |
| ventas costo imputado | 482 |
| filas limpias clientes | 4,200 |
| filas limpias productos | 164 |
| filas limpias ventas | 80,405 |

Total de filas de venta en cuarentena: **590** (detalle en `ventas_rechazadas.csv`).

## Validaciones posteriores a la limpieza

| Validación | Filas con error | Resultado |
|---|---:|---|
| clave_unica_dim_fecha | 0 | OK |
| clave_unica_dim_cliente | 0 | OK |
| clave_unica_dim_producto | 0 | OK |
| clave_unica_dim_tienda | 0 | OK |
| clave_unica_fact_ventas | 0 | OK |
| integridad_fact_ventas_fecha | 0 | OK |
| integridad_fact_ventas_cliente_id | 0 | OK |
| integridad_fact_ventas_producto_id | 0 | OK |
| integridad_fact_ventas_tienda_id | 0 | OK |
| sin_nulos_fact_ventas | 0 | OK |
| sin_nulos_dim_cliente | 0 | OK |
| sin_nulos_dim_producto | 0 | OK |
| sin_nulos_dim_tienda | 0 | OK |
| cantidad_positiva | 0 | OK |
| precio_positivo | 0 | OK |
| costo_positivo | 0 | OK |
| descuento_entre_0_y_90pct | 0 | OK |
| costo_lista_menor_que_precio_lista | 0 | OK |
| venta_neta_cuadra | 0 | OK |
| margen_cuadra | 0 | OK |
| venta_posterior_al_alta_del_cliente | 0 | OK |
| venta_posterior_a_apertura_de_tienda | 0 | OK |
| pedido_consistente | 0 | OK |
| calendario_sin_huecos | 0 | OK |

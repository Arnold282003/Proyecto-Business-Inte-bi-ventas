-- ============================================================================
-- Importa los CSV limpios a staging usando el cliente de línea de comandos
-- sqlite3 (3.32+). Ejecutar desde la carpeta raíz del proyecto.
-- (Si no tienes el cliente sqlite3 usa:  python sql/sqlite/run_sqlite.py)
-- ============================================================================
.mode csv
.import --skip 1 data/clean/dim_fecha.csv stg_fecha
.import --skip 1 data/clean/dim_cliente.csv stg_cliente
.import --skip 1 data/clean/dim_producto.csv stg_producto
.import --skip 1 data/clean/dim_tienda.csv stg_tienda
.import --skip 1 data/clean/fact_ventas.csv stg_ventas

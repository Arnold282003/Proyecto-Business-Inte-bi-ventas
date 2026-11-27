-- ============================================================================
-- Importa los CSV limpios a staging. \copy es un comando de psql (lee el archivo
-- desde TU equipo, no desde el servidor). Ejecutar desde la raíz del proyecto.
-- Cada \copy debe ocupar una sola línea.
-- ============================================================================
\copy stg.fecha FROM 'data/clean/dim_fecha.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
\copy stg.cliente FROM 'data/clean/dim_cliente.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
\copy stg.producto FROM 'data/clean/dim_producto.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
\copy stg.tienda FROM 'data/clean/dim_tienda.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
\copy stg.ventas FROM 'data/clean/fact_ventas.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')

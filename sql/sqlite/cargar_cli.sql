-- Carga completa con el cliente sqlite3, desde la carpeta raíz del proyecto:
--   sqlite3 data/novamarket.db ".read sql/sqlite/cargar_cli.sql"
.bail on
.read sql/sqlite/01_esquema.sql
.read sql/sqlite/02_importar_csv.sql
.read sql/sqlite/03_carga_modelo.sql
.read sql/sqlite/04_vistas.sql
.mode list
SELECT 'fact_ventas: ' || COUNT(*) || ' filas cargadas' FROM fact_ventas;

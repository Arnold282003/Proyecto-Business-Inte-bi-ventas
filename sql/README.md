# SQL

## Modelo en estrella

![Modelo en estrella](modelo_estrella.png)

```mermaid
erDiagram
    dim_fecha    ||--o{ fact_ventas : fecha
    dim_cliente  ||--o{ fact_ventas : cliente_id
    dim_producto ||--o{ fact_ventas : producto_id
    dim_tienda   ||--o{ fact_ventas : tienda_id
    fact_ventas {
        int venta_id PK
        text pedido_id
        date fecha FK
        text cliente_id FK
        text producto_id FK
        text tienda_id FK
        int cantidad
        numeric precio_unitario
        numeric descuento_pct
        numeric costo_unitario
        numeric venta_bruta
        numeric descuento_monto
        numeric venta_neta
        numeric costo_total
        numeric margen
        int costo_imputado
    }
    dim_fecha {
        date fecha PK
        int fecha_key
        int anio
        int mes
        text anio_mes
    }
    dim_cliente {
        text cliente_id PK
        text segmento
        text region
        date fecha_alta
    }
    dim_producto {
        text producto_id PK
        text categoria
        text subcategoria
        text marca
    }
    dim_tienda {
        text tienda_id PK
        text region
        text canal
        date fecha_apertura
    }
```

Las claves son los códigos de negocio (`C00001`, `P0001`, `T01`): son estables en este ejercicio. En un almacén
real con historial de cambios usarías claves sustitutas y dimensiones de cambio lento.

## Archivos (iguales en `sqlite/` y `postgresql/`)

| Archivo | Contenido |
|---|---|
| `01_esquema.sql` | Tablas de staging y modelo con claves y restricciones |
| `02_importar_csv.sql` | Importación para la línea de comandos (`.import` o `\copy`) |
| `03_carga_modelo.sql` | De staging al modelo e índices |
| `04_vistas.sql` | 5 vistas de análisis |
| `05_consultas.sql` | 13 consultas |

## Consultas

| ID | Pregunta | Técnica |
|---|---|---|
| q01 | KPIs y crecimiento anual | CTE, `LAG` |
| q02 | YTD, media móvil, interanual | `SUM/AVG OVER`, `LAG 12` |
| q03 | Top 10 productos | `ROW_NUMBER` |
| q04 | Top 3 por categoría | `PARTITION BY` |
| q05 | Participación categoría-región | `SUM OVER` |
| q06 | Concentración de clientes | `NTILE`, acumulado |
| q07 | Rentabilidad por descuento | Agregación condicional |
| q08 | Ranking de tiendas y cambios | `RANK`, `LAG` |
| q09 | Retención por cohortes | CTE encadenadas |
| q10 | Segmentación RFM | `NTILE`, `CASE` |
| q11 | Nuevos frente a recurrentes | CTE, `COUNT DISTINCT` condicional |
| q12 | Canasta: soporte y lift | Auto-unión |
| q13 | Mezcla de canales | `SUM OVER (PARTITION BY)` |

Sobre q12: el generador elige los productos de un pedido casi de forma independiente (solo influye el segmento
del cliente). La consulta muestra la técnica; **no saques recomendaciones de venta cruzada de esos lift**.

## SQLite

Sin instalar nada (solo Python):

```powershell
python sql/sqlite/run_sqlite.py
```

```powershell
python sql/sqlite/run_sqlite.py --solo q09
```

Con el cliente `sqlite3` 3.32 o superior, desde la raíz del proyecto:

```powershell
sqlite3 data/novamarket.db ".read sql/sqlite/cargar_cli.sql"
```

También puedes abrir `data/novamarket.db` con *DB Browser for SQLite*. Si no existe, ejecuta antes el primer comando.

## PostgreSQL (12 o superior; probado en 12 y 17)

> La carga ejecuta `DROP SCHEMA ... CASCADE` sobre `stg` y `dw`. Usa una base dedicada.

Con `psql` (desde la raíz del proyecto, con la base ya creada):

```powershell
psql -U postgres -d novamarket -f sql/postgresql/cargar_todo.psql
```

Desde Python (requiere `psycopg2-binary`; pasa la contraseña con la variable de entorno `PGPASSWORD`, nunca la
guardes en el repositorio):

```powershell
python python/run_etl.py --postgres "host=localhost dbname=novamarket user=postgres"
```

En **pgAdmin** los comandos `\copy` no funcionan: ejecuta `01_esquema.sql`, importa cada CSV en su tabla `stg.*`
con *Import/Export Data* (con encabezado y UTF-8; `dim_fecha.csv` → `stg.fecha`, `dim_cliente.csv` → `stg.cliente`,
`dim_producto.csv` → `stg.producto`, `dim_tienda.csv` → `stg.tienda`, `fact_ventas.csv` → `stg.ventas`) y después
ejecuta `03` y `04`. Esta ruta con pgAdmin **no se probó**.

Para comparar PostgreSQL con SQLite (también recrea `stg` y `dw`):

```powershell
$env:NOVAMARKET_PG_DSN = "host=localhost dbname=novamarket user=postgres"
```

```powershell
python -m unittest discover -s tests -v
```

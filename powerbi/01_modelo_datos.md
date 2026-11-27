# Modelo de datos en Power BI

Modelo en **estrella**: una tabla de hechos y cuatro dimensiones, más tres tablas auxiliares.
El modo es **Importar** desde los CSV de `data/clean/`.

![Modelo en estrella](../docs/img/modelo_estrella.png)

```mermaid
erDiagram
    Calendario ||--o{ Ventas : "Fecha"
    Clientes   ||--o{ Ventas : "ClienteID"
    Productos  ||--o{ Ventas : "ProductoID"
    Tiendas    ||--o{ Ventas : "TiendaID"
```

## Tablas

| Tabla en Power BI | Origen | Filas | Rol |
|---|---|---:|---|
| `Ventas` | `fact_ventas.csv` | 80,405 | Hechos. Grano: una línea de pedido |
| `Calendario` | `dim_fecha.csv` | 1,096 | Dimensión de fechas (2023-01-01 a 2025-12-31) |
| `Clientes` | `dim_cliente.csv` + `cliente_rfm.csv` | 4,200 | Dimensión de clientes con su segmento RFM |
| `Productos` | `dim_producto.csv` | 164 | Dimensión de productos |
| `Tiendas` | `dim_tienda.csv` | 17 | Dimensión de tiendas, regiones y canal |
| `Pronostico` | `pronostico_ventas.csv` | 18 | **Sin relaciones** (incluye meses de 2026) |
| `Top N` | calculada en DAX | 5 | Parámetro desconectado para el segmentador |
| `_Medidas` | calculada en DAX | 1 | Contenedor de las 88 medidas |

> El canal de venta (`Tienda física` u `Online`) es un atributo de **Tiendas**: cada región tiene una tienda online.
> Para el análisis geográfico usa `Tiendas[Región]`. `Clientes[Región Cliente]` es la residencia del cliente.

## Relaciones

Todas son **varios a uno (\*:1)**, activas y con filtro **en una sola dirección** (de la dimensión a los hechos).

| Desde (muchos) | Hacia (uno) |
|---|---|
| `Ventas[Fecha]` | `Calendario[Fecha]` |
| `Ventas[ClienteID]` | `Clientes[ClienteID]` |
| `Ventas[ProductoID]` | `Productos[ProductoID]` |
| `Ventas[TiendaID]` | `Tiendas[TiendaID]` |

## Configuración obligatoria

1. **Tabla de fechas:** marcar `Calendario` como tabla de fechas usando `Calendario[Fecha]`.
2. **Desactivar** *Fecha y hora automáticas*.
3. **Ordenar por columna:**

| Columna | Ordenar por |
|---|---|
| `Calendario[Mes]` | `Calendario[Num Mes]` |
| `Calendario[Mes Corto]` | `Calendario[Num Mes]` |
| `Calendario[Día Semana]` | `Calendario[Num Día Semana]` |
| `Clientes[Segmento RFM]` | `Clientes[Orden Segmento RFM]` |

## Jerarquías

| Tabla | Jerarquía | Niveles |
|---|---|---|
| Calendario | Jerarquía Fecha | Año > Trimestre > Mes > Fecha |
| Productos | Jerarquía Producto | Categoría > Subcategoría > Producto |
| Tiendas | Jerarquía Geográfica | Región > Ciudad > Tienda |

## Columnas que conviene ocultar

* `Ventas`: todas las columnas **excepto** `Descuento %` (eje del análisis de descuentos) y
  `Meses desde Primera Compra` (cohortes). Los importes se analizan solo con medidas.
* Claves: `ProductoID` y `TiendaID` en sus dimensiones. Deja **visible** `Clientes[ClienteID]` (lo usa la tabla de mejores clientes).
* Columnas de orden: `Num Mes`, `Num Trimestre`, `Num Día Semana`, `Orden Segmento RFM`, `FechaKey`.

Formato de `Ventas[Descuento %]`: porcentaje sin decimales. En `Año`, `Resumen = No resumir`.

## Nombres de columnas

Las consultas de [`power_query/`](power_query/) renombran las columnas de los CSV a nombres de negocio
(por ejemplo `venta_neta` → `Venta Neta`). **Las medidas DAX dependen de esos nombres exactos.**

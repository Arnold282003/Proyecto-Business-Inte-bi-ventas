# Proyecto de Business Intelligence - Power BI

Análisis de ventas, rentabilidad, clientes y productos de NovaMarket, una tienda ficticia con locales físicos y venta online. Los datos son sintéticos y van de 2023 a 2025.

## Dashboard

[Descargar NovaMarket.pbix](https://github.com/Arnold282003/Proyecto-Business-Inte-bi-ventas/raw/main/powerbi/NovaMarket.pbix)

![Resumen ejecutivo](docs/img/powerbi_1_resumen.jpg)

<details>
<summary>Ver las demás páginas</summary>

### Ventas y tendencias

![Ventas y tendencias](docs/img/powerbi_2_tendencias.jpg)

### Rentabilidad y descuentos

![Rentabilidad y descuentos](docs/img/powerbi_3_rentabilidad.jpg)

### Productos Top N

![Productos Top N](docs/img/powerbi_4_productos.jpg)

### Clientes

![Clientes](docs/img/powerbi_5_clientes.jpg)

### Detalle de producto

![Detalle de producto](docs/img/powerbi_6_detalle.jpg)

</details>

## Pregunta de negocio

¿Cómo van las ventas y la rentabilidad, y qué productos, canales, regiones y clientes explican los resultados?

## Resultados principales

| Año | Ventas netas | Margen % | Pedidos | Ticket promedio |
|---|---:|---:|---:|---:|
| 2023 | $3,020,769 | 26.5 % | 11,448 | $263.87 |
| 2024 | $3,630,420 | 26.0 % | 13,360 | $271.74 |
| 2025 | $4,061,104 | 24.8 % | 14,676 | $276.72 |

- Las ventas crecieron 20.2 % en 2024 y 11.9 % en 2025.
- El margen bajó, sobre todo porque en Tecnología el costo subió más que el precio.
- En 2025, Tecnología tuvo el 50.2 % de las ventas, pero solo el 35.5 % del margen.
- Con un descuento del 30 % casi no queda margen (0.1 % en el periodo completo).
- La venta online pasó del 24.0 % al 36.5 % del total.
- El 29.4 % de los clientes genera el 80 % de las ventas.

También se hizo una segmentación de clientes RFM y un pronóstico de ventas. El grupo "Campeones" es el 22.2 % de los compradores y suma el 54.8 % de las ventas. El pronóstico tuvo un error promedio de 7.25 % al probarlo con 2025 y estima entre $2.04 y $2.15 millones para el primer semestre de 2026.

## Recomendaciones

- Revisar los costos y precios de los productos de Tecnología.
- Controlar los descuentos altos.
- Crear acciones para mantener a los mejores clientes y recuperar a los que dejaron de comprar.

## Herramientas

Power BI (Power Query y DAX), Python (pandas y Matplotlib), Jupyter Notebook, SQL, SQLite y PostgreSQL.

## Flujo del proyecto

Datos sin limpiar → limpieza con Python → base de datos en modelo estrella → análisis → dashboard en Power BI

![Modelo en estrella](docs/img/modelo_estrella.png)

## Cómo ejecutarlo

Para crear la base SQLite y ejecutar las consultas solo se necesita Python 3.10 o superior:

```powershell
python sql/sqlite/run_sqlite.py
```

Para ejecutar todo el proyecto:

```powershell
pip install -r requirements.txt
```

```powershell
python python/run_all.py --notebook
```

Para usar PostgreSQL, revisa las instrucciones de [sql/README.md](sql/README.md). La carga reemplaza los esquemas `stg` y `dw`, así que conviene usar una base de datos nueva.

Para actualizar los datos en Power BI, guarda el proyecto en `C:\bi-ventas-powerbi\` o cambia el parámetro `RutaDatos` por la ruta de tu carpeta `data\clean\`.

## Estructura

```text
data/        datos originales y limpios
python/      generación de datos, limpieza y análisis
notebooks/   análisis exploratorio y conclusiones
sql/         modelo, vistas y consultas
powerbi/     dashboard, medidas DAX y documentación
docs/        gráficos y capturas
tests/       pruebas del proyecto
```

## Licencia

[MIT](LICENSE)

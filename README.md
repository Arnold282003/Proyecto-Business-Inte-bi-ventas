# Proyecto de Business Intelligence — Power BI

**Análisis de ventas, rentabilidad, clientes y productos de NovaMarket**, una cadena minorista **ficticia** con
tiendas físicas y online en cuatro regiones (2023-2025). Cubre el ciclo completo: datos sucios, ETL con controles
de calidad, modelo en estrella, SQL, análisis en Python, dos modelos sencillos y el diseño de un dashboard en Power BI.

> **Datos 100 % sintéticos** (semilla fija). Los patrones se diseñaron en el generador: el proyecto demuestra el
> método de trabajo, no hallazgos sobre un mercado real. Los importes están en una moneda genérica ($).

## Dashboard en Power BI

**[⬇ Descargar NovaMarket.pbix](https://github.com/Arnold282003/Proyecto-Business-Inte-bi-ventas/raw/main/powerbi/NovaMarket.pbix)** (3 MB, 6 páginas)

![Resumen ejecutivo](docs/img/powerbi_1_resumen.jpg)

*Captura real de Power BI Desktop.*

### Cómo abrirlo

1. Instala [Power BI Desktop](https://www.microsoft.com/es-es/power-platform/products/power-bi/desktop)
   (gratuito, solo Windows).
2. Descarga el archivo con el enlace de arriba.
3. Ábrelo. **Los datos vienen incluidos:** no hace falta actualizar, ni Python, ni una base de datos.

GitHub no muestra archivos `.pbix` en el navegador; abajo tienes las capturas de las demás páginas.

<details>
<summary><b>Ver las otras 5 páginas</b></summary>

### 2. Ventas y tendencias

![Ventas y tendencias](docs/img/powerbi_2_tendencias.jpg)

### 3. Rentabilidad y descuentos

![Rentabilidad y descuentos](docs/img/powerbi_3_rentabilidad.jpg)

### 4. Productos Top N

![Productos Top N](docs/img/powerbi_4_productos.jpg)

### 5. Clientes

![Clientes](docs/img/powerbi_5_clientes.jpg)

### 6. Detalle de producto

![Detalle de producto](docs/img/powerbi_6_detalle.jpg)

</details>

## Pregunta de negocio

> ¿Cómo crecen las ventas de NovaMarket y qué está pasando con su rentabilidad? ¿Qué productos, canales, regiones y
> clientes explican los resultados, y dónde conviene actuar?

## Hallazgos clave

![Resultados anuales](docs/img/02_kpis_anuales.png)

| Año | Ventas netas | Margen bruto | Margen % | Pedidos | Ticket promedio |
|---|---:|---:|---:|---:|---:|
| 2023 | $3,020,769 | $801,299 | 26.5 % | 11,448 | $263.87 |
| 2024 | $3,630,420 | $944,069 | 26.0 % | 13,360 | $271.74 |
| 2025 | $4,061,104 | $1,008,377 | 24.8 % | 14,676 | $276.72 |

1. **Se crece, pero se gana proporcionalmente menos.** Las ventas subieron 20.2 % en 2024 y 11.9 % en 2025; el
   margen bruto, 17.8 % y solo 6.8 %. Sin la tienda abierta en 2024, las ventas de 2025 crecieron 10.2 %.
2. **La caída del margen en 2025 viene del costo de Tecnología, no de más descuento.** De −1.17 puntos, −1.06 son
   efecto tasa (−0.92 de Tecnología) y −0.11 efecto mezcla. El descuento medio de Tecnología se mantuvo en 6.4 %,
   pero su costo subió más que su precio.
3. **Vender más no es ganar más.** En 2025 Tecnología aportó el 50.2 % de las ventas y el 35.5 % del margen
   (margen 17.5 %). Hogar y Decoración aportó el 8.1 % de las ventas y el 15.9 % del margen (48.8 %). El producto
   más vendido del periodo, *Laptop Kaisen LA-121*, deja 9.9 % de margen.
4. **Los descuentos altos casi eliminan el margen:** 30.4 % sin descuento, 12.0 % con 20 % y 0.1 % con 30 %
   (20.1 % de esas líneas se venden con pérdida).
5. **El canal online pasó del 24.0 % al 36.5 % de las ventas.** En 2025 aplicó más descuento que la tienda física
   (7.0 % frente a 5.8 %) y obtuvo menos margen (24.4 % frente a 25.1 %).
6. **Regiones desiguales en 2025:** Centro +16.1 %, Norte +12.2 %, Oriente +6.4 %, Sur +4.8 %. En Oriente, la tienda
   existente bajó de 228 mil (2023) a 125 mil (2025) tras abrir una segunda: señal compatible con canibalización
   (no es una prueba causal).
7. **Estacionalidad:** noviembre y diciembre concentran cerca del 23 % de las ventas de cada año.
8. **Concentración:** el 29.4 % de los clientes genera el 80 % de las ventas. En las cohortes de 2024, el 33.4 %
   vuelve a comprar al mes siguiente y el 21.9 % compra en el mes 12.

![Margen por descuento](docs/img/04_margen_por_descuento.png)

### Modelos

**Segmentación RFM** (`python/modelo_rfm.py`). Al 31/12/2025 hay 859 *Campeones* (22.2 % de los compradores) que
suman el 54.8 % de las ventas del periodo. Validación temporal (segmentar al 30/06/2025 y observar el semestre
siguiente):

| Métrica | Valor |
|---|---:|
| Tasa de recompra general | 34.4 % |
| Tasa de recompra de *Campeones* (lift 2.30) | 79.2 % |
| Venta futura concentrada en el 20 % con mejor puntaje | 66.3 % |
| AUC del puntaje RFM sumado | 0.783 |
| AUC usando solo la recencia | **0.915** |

La **recencia sola predice la recompra mejor que el puntaje RFM**. RFM sirve para diseñar acciones por segmento,
pero no es el mejor predictor. En parte se debe a que el generador simula abandonos definitivos.

**Pronóstico mensual** (`python/modelo_pronostico.py`), backtest de 2025 con origen móvil:

| Modelo | MAPE (1 mes vista) | MAPE (6 meses, jul-dic 2025) |
|---|---:|---:|
| Ingenuo estacional (línea base) | 10.64 % | 13.28 % |
| Estacional con tendencia reciente | 10.21 % | 7.33 % |
| **Regresión logarítmica** (tendencia + mes) | **7.25 %** | **5.72 %** |

Para enero-junio de 2026 la regresión proyecta **$2.15 M (+19.1 %)**. Debe leerse como **escenario alto**: usa la
tendencia de tres años y compara contra un primer semestre 2025 flojo. El segundo modelo da **$2.04 M (+13.4 %)**.
El modelo se eligió con el mismo backtest que se reporta, hay solo 36 meses y los datos sintéticos son más
regulares que los reales.

### Recomendaciones

1. Seguir **margen y margen %** junto a las ventas.
2. Revisar costos y precios de Tecnología (en especial laptops).
3. Probar un **tope de descuento del 20 %** en Tecnología con un experimento A/B; estos datos no miden cuántas
   ventas dependen del descuento.
4. Impulsar la venta cruzada de Hogar y Decoración y Muebles.
5. Fidelizar *Campeones* y *Leales* y medir la reactivación de *En riesgo* contra un grupo de control.
6. Analizar la zona de influencia antes de abrir tiendas.

## Arquitectura

```mermaid
flowchart LR
    G[generar_datos.py<br/>semilla 42] --> R[(data/raw<br/>CSV sucios)]
    R --> E[ETL: extraer, limpiar, validar]
    E --> Q[(data/quality<br/>reporte y cuarentena)]
    E --> C[(data/clean<br/>CSV en estrella)]
    C --> S[(SQLite)]
    C --> P[(PostgreSQL<br/>opcional)]
    C --> A[EDA, RFM y pronóstico]
    A --> D[docs: gráficos y métricas]
    A --> C
    C --> B[Power BI<br/>Power Query + DAX]
```

Modelo en estrella (grano: una línea de pedido):

![Modelo en estrella](docs/img/modelo_estrella.png)

## Calidad de datos

De **81,718** filas de venta crudas se obtienen **80,405** limpias: se eliminan 723 duplicados y se envían 590 filas
a cuarentena con su motivo. Además, se imputan 482 costos vacíos (marcados con `costo_imputado`). Después se
ejecutan 24 validaciones; si una falla, no se carga la base. Detalle en
[`data/quality/reporte_calidad.md`](data/quality/reporte_calidad.md).

Como la "verdad" sintética se puede regenerar, una prueba comprueba que el ETL recupera exactamente las líneas de
venta originales. Los problemas inyectados son conocidos y recuperables: con datos reales la limpieza sería menos perfecta.

## Tecnologías

| Área | Herramientas |
|---|---|
| Datos y ETL | Python, pandas, NumPy |
| Base de datos | SQLite (sin instalación) y PostgreSQL |
| SQL | Esquema en estrella, vistas, CTE, funciones de ventana, Top N, cohortes, RFM, canasta |
| Análisis | Jupyter Notebook, Matplotlib |
| BI | Power BI Desktop, Power Query (M), DAX, PBIP/TMDL |

## Cómo reproducirlo

### Opción A: solo SQL, sin instalar paquetes

Necesitas únicamente Python 3.10 o superior.

```powershell
python sql/sqlite/run_sqlite.py
```

Crea `data/novamarket.db` desde los CSV limpios y ejecuta las 13 consultas. La base no se incluye en el
repositorio porque se genera con este comando.

### Opción B: proyecto completo

```powershell
python -m venv .venv
```

```powershell
.\.venv\Scripts\Activate.ps1
```

```powershell
pip install -r requirements.txt
```

```powershell
python python/run_all.py --notebook
```

```powershell
python -m unittest discover -s tests
```

En Linux o macOS, activa el entorno con `source .venv/bin/activate`. Si PowerShell bloquea la activación, usa
directamente `.\.venv\Scripts\python.exe`. Para abrir el notebook usa VS Code (extensión Jupyter) o
`pip install jupyterlab`.

### PostgreSQL

Usa una base **vacía y dedicada**: la carga borra y recrea los esquemas `stg` y `dw`.

```powershell
createdb -U postgres novamarket
```

```powershell
psql -U postgres -d novamarket -f sql/postgresql/cargar_todo.psql
```

```powershell
psql -U postgres -d novamarket -f sql/postgresql/05_consultas.sql
```

En Windows, si `psql` no se reconoce, usa la ruta completa (por ejemplo
`C:\Program Files\PostgreSQL\17\bin\psql.exe`); si hay errores de codificación, define antes
`$env:PGCLIENTENCODING = "UTF8"`. Más opciones en [`sql/README.md`](sql/README.md).

### Power BI

Para **ver** el dashboard basta el `.pbix`. Para **volver a cargar** los datos, deja el proyecto en
`C:\bi-ventas-powerbi\` o cambia el parámetro `RutaDatos` (*Transformar datos > Editar parámetros*) a tu carpeta
`data\clean\`, con `\` final. El ZIP de GitHub crea la carpeta `Proyecto-Business-Inte-bi-ventas-main`.

| Documento | Contenido |
|---|---|
| [Modelo de datos](powerbi/01_modelo_datos.md) | Tablas, relaciones, jerarquías |
| [Medidas DAX](powerbi/02_medidas_dax.md) · [script](powerbi/medidas.dax) | 88 medidas |
| [Diseño del dashboard](powerbi/03_diseno_dashboard.md) | Posiciones, campos y filtros de cada página |
| [Guía y solución de problemas](powerbi/04_guia_paso_a_paso.md) | Cómo armarlo a mano |
| [Valores de control](powerbi/valores_de_control.md) | Cifras verificadas de las medidas |
| [Paleta](powerbi/paleta_colores.md) · [tema](powerbi/tema_novamarket.json) | Colores |
| [Proyecto PBIP](powerbi/pbip/LEEME.md) | El mismo informe en archivos de texto, apto para Git |

## Verificación

| Elemento | Estado |
|---|---|
| Pipeline de Python completo y notebook | ✅ Ejecutados (Windows, Python 3.12) |
| SQLite: carga y 13 consultas | ✅ Ejecutadas con Python y con el cliente `sqlite3` |
| PostgreSQL 12 y 17: carga y 13 consultas | ✅ Mismos resultados que SQLite (tolerancia de redondeo 0.02) |
| SQL frente a pandas (KPIs, cohortes, RFM, Pareto) | ✅ Pruebas automáticas |
| Cifras de este README | ✅ Comparadas con los resultados generados (`tests/test_readme.py`) |
| Power BI Desktop 2.149: Power Query, modelo, 6 páginas | ✅ Abiertos, cargados y revisados |
| DAX: 37 cifras de control frente a pandas | ✅ 37 de 37 coinciden |
| DAX: las 88 medidas se ejecutan | ✅ Sin errores (ejecutar no equivale a comprobar el valor de cada una) |
| DAX frente a SQL: ventas mensuales, YTD, media móvil, cohortes, Top 10, RFM | ✅ 658 de 658 comparaciones |
| `NovaMarket.pbix` abierto desde una copia aislada | ✅ Muestra los datos sin actualizar |
| Armado manual siguiendo la guía paso a paso | ⚠️ No probado |

**Qué no incluye el informe:** formato condicional por medida, degradado en las matrices y obtención de detalles
(la página 6 usa un selector de producto).

## Estructura de carpetas

```text
Proyecto-Business-Inte-bi-ventas/
├── README.md  ·  requirements.txt  ·  LICENSE  ·  .gitignore  ·  .gitattributes
├── data/
│   ├── raw/            CSV "sucios" (clientes, productos, tiendas, ventas por año)
│   ├── clean/          CSV limpios en estrella + RFM + pronóstico
│   ├── quality/        reporte de calidad y filas rechazadas
│   └── novamarket.db   base SQLite (se genera; no está en el repositorio)
├── python/
│   ├── etl/            extraer.py · limpiar.py · validar.py · cargar.py
│   ├── run_all.py      reproduce todo
│   ├── generar_datos.py · run_etl.py · eda.py · analisis.py · graficos.py
│   ├── modelo_rfm.py · modelo_pronostico.py
│   └── valores_control.py · ejecutar_notebook.py · config.py
├── notebooks/          01_eda_conclusiones.ipynb (ejecutado)
├── sql/
│   ├── sqlite/         esquema, carga, vistas, consultas y run_sqlite.py
│   ├── postgresql/     esquema, carga, vistas y consultas
│   └── README.md · modelo_estrella.png
├── powerbi/            NovaMarket.pbix, DAX, Power Query, diseño, tema, guía y pbip/
├── docs/               img/ (gráficos y capturas), resultados/, guia_github.md
└── tests/              pruebas automáticas (unittest)
```

## Limitaciones

* Datos sintéticos sin devoluciones, inventario ni gastos operativos: el margen es **bruto**.
* Las relaciones observadas no implican causalidad.
* La meta de ventas del dashboard (año anterior + 10 %) es un supuesto ilustrativo.
* El segmento RFM es una foto al 31/12/2025: al filtrar años anteriores no cambia.

## Licencia

[MIT](LICENSE).

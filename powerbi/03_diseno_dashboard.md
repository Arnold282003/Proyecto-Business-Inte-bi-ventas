# Diseño del dashboard

Lienzo **16:9 (1280 × 720)** en todas las páginas. Posición y tamaño se escriben en *Formato del visual > General > Propiedades* (X, Y, Ancho, Alto).

Las imágenes son **capturas reales** del informe. Las tablas describen el diseño de partida; al probarlo en
Power BI se hicieron los ajustes de abajo. Ante una diferencia, manda el `.pbix`.

| Página | Ajuste en el informe final |
|---|---|
| Todas | Segmentadores en Y = 2 con alto 64. El formato condicional por medida, los degradados y la línea constante que citan las tablas **no se aplicaron** (son mejoras opcionales) |
| 1 | Tarjetas de 240 × 78 y, debajo, una tarjeta de texto de 240 × 34 con [Texto Crecimiento Ventas], [Texto Crecimiento Margen], [Texto Variación Margen], [Texto Crecimiento Pedidos] y [Texto Crecimiento Ticket] |
| 2 | V3: filas por mes y columnas por año. No se añadió el cuadro de texto sobre V5 |
| 3 | V5: Eje Mes Corto, Leyenda Año, Valores [% Margen] ("Margen % mensual por año"). Respeta el segmentador de Canal y Categoría, y muestra los tres años |
| 4 | V1 y V2 con alto 268; V3 y V4 en Y = 452 con alto 260 |
| 5 | V1 respeta el segmentador de Año. V3 con ancho 688; V4 en X = 716 con ancho 548 |
| 6 | Segmentador de producto en lugar de botón, título dinámico y obtención de detalles. La página es visible |

## Reglas generales

* Tema: importar [`tema_novamarket.json`](tema_novamarket.json). Colores en [`paleta_colores.md`](paleta_colores.md).
* El color sigue a la entidad: Tienda física siempre azul y Online siempre naranja.
* Un solo eje Y por gráfico; no usar gráficos de doble eje.
* Sincronizar el segmentador de Año entre las páginas 1 a 5 (*Ver > Sincronizar segmentaciones*).
* Para que un segmentador no afecte a un visual: selecciona el segmentador, *Formato > Editar interacciones* y elige el icono **Ninguna** sobre ese visual.
* Navegación: *Insertar > Botones > Navegador > Navegador de páginas* es opcional; si lo usas, ubícalo en el espacio libre del encabezado.
* En las páginas 2 a 5, pon el título con un cuadro de texto en X=16, Y=10, Ancho=520, Alto=48.

## Página 1: Resumen ejecutivo

**Pregunta que responde:** ¿Cómo va el negocio frente al año anterior?

![Captura de la página 1](../docs/img/powerbi_1_resumen.jpg)

| ID | Visual | Título | X, Y | Ancho × Alto | Campos | Formato y notas |
|---|---|---|---|---|---|---|
| T1 | Tarjeta | Título dinámico | 16, 10 | 520 × 48 | Campo: [Título Periodo] | Sin etiqueta de categoría. Debajo, en pequeño, [Texto Última Fecha]. |
| S1 | Segmentador | Año | 880, 10 | 188 × 48 | Calendario[Año] | Lista desplegable, selección única. Dejar **2025** seleccionado. |
| S2 | Segmentador | Región | 1076, 10 | 188 × 48 | Tiendas[Región] | Lista desplegable. |
| K1 | Tarjeta (nueva) | Ventas netas | 16, 68 | 240 × 108 | [Ventas Netas]; etiqueta de referencia [Texto Crecimiento Ventas] | Color del texto de referencia: valor de campo [Color Crecimiento Ventas]. |
| K2 | Tarjeta (nueva) | Margen bruto | 268, 68 | 240 × 108 | [Margen Bruto]; referencia [% Crecimiento Margen AA] |  |
| K3 | Tarjeta (nueva) | % Margen | 520, 68 | 240 × 108 | [% Margen]; referencia [Texto Variación Margen] | Color: [Color Variación Margen]. |
| K4 | Tarjeta (nueva) | Pedidos | 772, 68 | 240 × 108 | [Pedidos]; referencia [% Crecimiento Pedidos AA] |  |
| K5 | Tarjeta (nueva) | Ticket promedio | 1024, 68 | 240 × 108 | [Ticket Promedio]; referencia [% Crecimiento Ticket AA] |  |
| V1 | Gráfico de líneas | Ventas netas por mes vs año anterior | 16, 188 | 820 × 264 | Eje X: Calendario[Mes Corto]; Eje Y: [Ventas Netas], [Ventas AA] | Ventas Netas azul 2 px; Ventas AA gris #898781 discontinua. Leyenda arriba. |
| V2 | Barras agrupadas | Ventas por región | 848, 188 | 416 × 264 | Eje Y: Tiendas[Región]; Eje X: [Ventas Netas]; Información en pantalla: [% Crecimiento Ventas AA], [% Margen] | Orden descendente por ventas. Etiquetas de datos. |
| V3 | Matriz | Resultados por categoría | 16, 464 | 820 × 240 | Filas: Productos[Categoría]; Valores: [Ventas Netas], [% Crecimiento Ventas AA], [Margen Bruto], [% Margen], [% Part. Categoría] | % Margen: color de fuente por valor de campo [Color Margen]. |
| V4 | Barras 100 % apiladas | Peso de cada canal por año | 848, 464 | 416 × 240 | Eje Y: Calendario[Año]; Leyenda: Tiendas[Canal]; Eje X: [Ventas Netas] | Tienda física azul, Online naranja. **Editar interacciones: S1 no filtra este visual.** |

**Filtros:** Ninguno a nivel de página. El año se controla con S1.

## Página 2: Ventas y tendencias

**Pregunta que responde:** ¿Cuál es la tendencia, la estacionalidad y lo que cabe esperar?

![Captura de la página 2](../docs/img/powerbi_2_tendencias.jpg)

| ID | Visual | Título | X, Y | Ancho × Alto | Campos | Formato y notas |
|---|---|---|---|---|---|---|
| S1 | Segmentador | Año | 640, 10 | 148 × 48 | Calendario[Año] | Selección única; 2025. |
| S2 | Segmentador | Región | 796, 10 | 150 × 48 | Tiendas[Región] |  |
| S3 | Segmentador | Canal | 954, 10 | 150 × 48 | Tiendas[Canal] |  |
| S4 | Segmentador | Categoría | 1112, 10 | 152 × 48 | Productos[Categoría] |  |
| K1 | Tarjeta | Ventas YTD | 16, 68 | 300 × 92 | [Ventas YTD] |  |
| K2 | Tarjeta | Crecimiento YTD | 332, 68 | 300 × 92 | [% Crecimiento YTD] |  |
| K3 | Tarjeta | Últimos 12 meses | 648, 68 | 300 × 92 | [Ventas Últimos 12 Meses] |  |
| K4 | Tarjeta | Cumplimiento de meta | 964, 68 | 300 × 92 | [% Cumplimiento Meta] | Subtítulo: 'Meta ilustrativa: año anterior + 10 %'. |
| V1 | Gráfico de líneas | Tendencia de 36 meses y media móvil | 16, 172 | 832 × 232 | Eje X: Calendario[Año Mes]; Y: [Ventas Netas], [Ventas Media Móvil 3M] | Media móvil en naranja. **S1 no filtra este visual.** Eje X categórico. |
| V2 | Gráfico de líneas | Acumulado del año vs anterior | 860, 172 | 404 × 232 | Eje X: Calendario[Mes Corto]; Y: [Ventas YTD], [Ventas YTD AA] |  |
| V3 | Matriz (mapa de calor) | Ventas por mes y año | 16, 416 | 520 × 288 | Filas: Calendario[Año]; Columnas: Calendario[Mes Corto]; Valores: [Ventas Netas] | Formato condicional de fondo: degradado #cde2fb a #2a78d6; unidades en miles; sin totales. **S1 no filtra.** |
| V4 | Columnas | Ventas por día de la semana | 548, 416 | 300 × 288 | Eje X: Calendario[Día Semana]; Y: [Ventas Netas] |  |
| V5 | Gráfico de líneas | Pronóstico (escenario alto) | 860, 416 | 404 × 288 | Eje X: Pronostico[Mes Pronóstico] (fecha, no jerarquía); Y: [Real (serie pronóstico)], [Ventas Pronosticadas], [Pronóstico Límite Inferior], [Pronóstico Límite Superior] | Límites en gris discontinuo. La tabla Pronostico no está relacionada: los segmentadores no la filtran. Añadir texto: 'Regresión: 2.15 M ene-jun 2026; alternativa: 2.04 M'. |

**Filtros:** V5 no responde a segmentadores (tabla desconectada a propósito).

## Página 3: Rentabilidad y descuentos

**Pregunta que responde:** ¿Por qué cambia el margen y dónde se destruye?

![Captura de la página 3](../docs/img/powerbi_3_rentabilidad.jpg)

| ID | Visual | Título | X, Y | Ancho × Alto | Campos | Formato y notas |
|---|---|---|---|---|---|---|
| S1 | Segmentador | Año | 796, 10 | 150 × 48 | Calendario[Año] | Selección única; 2025. |
| S2 | Segmentador | Categoría | 954, 10 | 150 × 48 | Productos[Categoría] |  |
| S3 | Segmentador | Canal | 1112, 10 | 152 × 48 | Tiendas[Canal] |  |
| K1 | Tarjeta | % Margen | 16, 68 | 300 × 92 | [% Margen] |  |
| K2 | Tarjeta | Cambio de margen | 332, 68 | 300 × 92 | [Variación % Margen (pp)] | Color: [Color Variación Margen]. |
| K3 | Tarjeta | % Descuento | 648, 68 | 300 × 92 | [% Descuento] |  |
| K4 | Tarjeta | Líneas con pérdida | 964, 68 | 300 × 92 | [% Líneas con Pérdida] |  |
| V1 | Columnas | Margen % por nivel de descuento | 16, 172 | 412 × 252 | Eje X: Ventas[Descuento %] (tipo categórico); Y: [% Margen] | Etiquetas de datos. |
| V2 | Columnas | % de líneas con pérdida por descuento | 440, 172 | 408 × 252 | Eje X: Ventas[Descuento %]; Y: [% Líneas con Pérdida] |  |
| V3 | Barras agrupadas | Aporte de cada categoría al cambio de margen (efecto tasa) | 860, 172 | 404 × 252 | Eje Y: Productos[Categoría]; X: [Efecto Tasa Margen (pp)] | Color condicional: negativo #e34948, positivo #2a78d6. Requiere un año con año anterior. |
| V4 | Dispersión | Ventas vs margen por subcategoría | 16, 436 | 520 × 268 | Valores (detalle): Productos[Subcategoría]; X: [Ventas Netas]; Y: [% Margen]; Tamaño: [Unidades] | Un solo color; activar etiquetas de categoría. Línea constante en Y = margen medio. |
| V5 | Gráfico de líneas | Evolución mensual de margen y descuento | 548, 436 | 432 × 268 | Eje X: Calendario[Año Mes]; Y: [% Margen], [% Descuento] | Ambas son porcentajes: un solo eje. **S1 no filtra.** |
| V6 | Tabla | Puente de margen | 992, 436 | 272 × 268 | Productos[Categoría], [Efecto Tasa Margen (pp)], [Efecto Mezcla Margen (pp)] | Mostrar totales: su suma es el cambio de margen. |

**Filtros:** Ninguno a nivel de página.

## Página 4: Productos Top N

**Pregunta que responde:** ¿Qué productos sostienen las ventas y cuáles aportan margen?

![Captura de la página 4](../docs/img/powerbi_4_productos.jpg)

| ID | Visual | Título | X, Y | Ancho × Alto | Campos | Formato y notas |
|---|---|---|---|---|---|---|
| S1 | Segmentador | Año | 640, 10 | 148 × 48 | Calendario[Año] | Selección única; 2025. |
| S2 | Segmentador | Categoría | 796, 10 | 150 × 48 | Productos[Categoría] |  |
| S3 | Segmentador | Subcategoría | 954, 10 | 150 × 48 | Productos[Subcategoría] |  |
| S4 | Segmentador | Top N | 1112, 10 | 152 × 48 | 'Top N'[Top N] | Control deslizante de valor único o desplegable de selección única. Valor 10. |
| K1 | Tarjeta | Ventas del Top N | 16, 68 | 412 × 92 | [Ventas Top N Productos] |  |
| K2 | Tarjeta | Concentración del Top N | 440, 68 | 408 × 92 | [% Concentración Top N Productos] |  |
| K3 | Tarjeta | Unidades | 860, 68 | 404 × 92 | [Unidades] |  |
| V1 | Barras agrupadas | Top N productos por ventas | 16, 172 | 620 × 300 | Eje Y: Productos[Producto]; X: [Ventas Netas] | **Filtro de visual:** [Es Top N Producto] es 1. Orden descendente. |
| V2 | Treemap | Ventas por categoría y subcategoría | 648, 172 | 616 × 300 | Categoría: Productos[Categoría]; Detalles: Productos[Subcategoría]; Valores: [Ventas Netas] | Activar etiquetas de datos. |
| V3 | Tabla | Ranking detallado | 16, 484 | 856 × 220 | [Ranking Producto], Productos[Producto], Productos[Categoría], [Ventas Netas], [% Crecimiento Ventas AA], [% Margen], [% Part. dentro de Categoría] | **Filtro de visual:** [Es Top N Producto] es 1. Ordenar por Ranking. % Margen con color [Color Margen]. |
| V4 | Barras agrupadas | Margen % por marca | 884, 484 | 380 × 220 | Eje Y: Productos[Marca]; X: [% Margen] |  |

**Filtros:** V1 y V3: [Es Top N Producto] = 1 (filtro de nivel visual).

## Página 5: Clientes

**Pregunta que responde:** ¿Quiénes compran, vuelven y concentran el valor?

![Captura de la página 5](../docs/img/powerbi_5_clientes.jpg)

| ID | Visual | Título | X, Y | Ancho × Alto | Campos | Formato y notas |
|---|---|---|---|---|---|---|
| S1 | Segmentador | Año | 640, 10 | 148 × 48 | Calendario[Año] | Selección única; 2025. |
| S2 | Segmentador | Segmento | 796, 10 | 150 × 48 | Clientes[Segmento] |  |
| S3 | Segmentador | Segmento RFM | 954, 10 | 150 × 48 | Clientes[Segmento RFM] | El RFM está calculado al 31/12/2025. |
| S4 | Segmentador | Top N | 1112, 10 | 152 × 48 | 'Top N'[Top N] | Valor 10. |
| K1 | Tarjeta | Clientes activos | 16, 68 | 238 × 92 | [Clientes Activos] |  |
| K2 | Tarjeta | Clientes nuevos | 268, 68 | 238 × 92 | [Clientes Nuevos] |  |
| K3 | Tarjeta | % recurrentes | 520, 68 | 238 × 92 | [% Clientes Recurrentes] |  |
| K4 | Tarjeta | Venta por cliente | 772, 68 | 238 × 92 | [Venta por Cliente] |  |
| K5 | Tarjeta | Concentración Top N | 1024, 68 | 240 × 92 | [% Concentración Top N Clientes] |  |
| V1 | Columnas apiladas | Ventas de nuevos y recurrentes | 16, 172 | 640 × 252 | Eje X: Calendario[Año Mes]; Y: [Ventas Clientes Nuevos], [Ventas Clientes Recurrentes] | **S1 no filtra.** En 2023-01 todos aparecen como nuevos (inicio de los datos). |
| V2 | Barras agrupadas | Segmentos RFM: clientes vs ventas | 668, 172 | 596 × 252 | Eje Y: Clientes[Segmento RFM]; X: [% Part. Clientes], [% Part. del Total] | **S1 no filtra.** Filtro de visual: excluir 'Sin compras'. Renombrar series: '% de clientes', '% de ventas'. |
| V3 | Matriz (cohortes) | Retención por cohorte | 16, 436 | 760 × 268 | Filas: Clientes[Cohorte]; Columnas: Ventas[Meses desde Primera Compra]; Valores: [% Retención Cohorte] | Filtros de visual: Cohorte empieza por '2024'; Meses entre 1 y 12. Fondo en degradado azul. **S1 no filtra.** Sin totales. |
| V4 | Tabla | Mejores clientes | 788, 436 | 476 × 268 | [Ranking Cliente], Clientes[ClienteID], Clientes[Cliente], Clientes[Segmento], [Ventas Netas], [Pedidos] | **Filtro de visual:** [Es Top N Cliente] es 1. |

**Filtros:** V2: Segmento RFM distinto de 'Sin compras'. V3: ver notas del visual. V4: [Es Top N Cliente] = 1.

## Página 6: Detalle de producto

**Pregunta que responde:** Página de obtención de detalles (drillthrough) para un producto.

![Captura de la página 6](../docs/img/powerbi_6_detalle.jpg)

| ID | Visual | Título | X, Y | Ancho × Alto | Campos | Formato y notas |
|---|---|---|---|---|---|---|
| B1 | Botón | Atrás | 16, 12 | 44 × 44 | Se crea automáticamente al configurar la obtención de detalles |  |
| T1 | Tarjeta | Producto seleccionado | 72, 10 | 780 × 48 | Productos[Producto] (primero) |  |
| K1 | Tarjeta | Ventas | 16, 68 | 300 × 92 | [Ventas Netas] |  |
| K2 | Tarjeta | % Margen | 332, 68 | 300 × 92 | [% Margen] |  |
| K3 | Tarjeta | Unidades | 648, 68 | 300 × 92 | [Unidades] |  |
| K4 | Tarjeta | % Descuento | 964, 68 | 300 × 92 | [% Descuento] |  |
| V1 | Gráfico de líneas | Ventas mensuales del producto | 16, 172 | 1248 × 260 | Eje X: Calendario[Año Mes]; Y: [Ventas Netas] |  |
| V2 | Tabla | Desempeño por tienda | 16, 444 | 740 × 260 | Tiendas[Tienda], [Unidades], [Ventas Netas], [% Margen] |  |
| V3 | Barras agrupadas | Ventas por segmento de cliente | 768, 444 | 496 × 260 | Eje Y: Clientes[Segmento]; X: [Ventas Netas] |  |

**Filtros:** Campo de obtención de detalles: Productos[Producto]. Mantener todos los filtros: Sí. Ocultar la página.

# Medidas DAX (listas para copiar)

Son **88 medidas**, todas en la tabla `_Medidas`. Para crearlas una a una: *Inicio > Nueva medida*, pega `Nombre = expresión`. Para crearlas **todas a la vez** usa [`medidas.dax`](medidas.dax) en la vista de consultas DAX (guía, paso 7).

> Si tu Power BI usa coma decimal y punto y coma como separador de argumentos DAX, mira la sección de solución de problemas de la guía.

## Objetos previos (necesarios antes de las medidas)

**Tabla de medidas** (*Modelado > Nueva tabla*):

```dax
_Medidas = { BLANK () }
```

**Parámetro Top N** (*Modelado > Nueva tabla*):

```dax
Top N = SELECTCOLUMNS ( GENERATESERIES ( 5, 25, 5 ), "Top N", [Value] )
```

**Columna calculada** en la tabla `Ventas` (*Nueva columna*):

```dax
Meses desde Primera Compra = DATEDIFF ( RELATED ( Clientes[Primera Compra] ), Ventas[Fecha], MONTH )
```

## 01 Base

### Ventas Netas

*Formato: Moneda $, sin decimales.* Ventas después de descuentos.

```dax
Ventas Netas = SUM ( Ventas[Venta Neta] )
```

### Ventas Brutas

*Formato: Moneda $, sin decimales.* Ventas antes de descuentos.

```dax
Ventas Brutas = SUM ( Ventas[Venta Bruta] )
```

### Descuento Total

*Formato: Moneda $, sin decimales.*

```dax
Descuento Total = SUM ( Ventas[Descuento Monto] )
```

### % Descuento

*Formato: Porcentaje, 1 decimal.* Descuento efectivo ponderado.

```dax
% Descuento = DIVIDE ( [Descuento Total], [Ventas Brutas] )
```

### Costo Total

*Formato: Moneda $, sin decimales.*

```dax
Costo Total = SUM ( Ventas[Costo Total] )
```

### Margen Bruto

*Formato: Moneda $, sin decimales.* Venta neta menos costo del producto.

```dax
Margen Bruto = SUM ( Ventas[Margen] )
```

### % Margen

*Formato: Porcentaje, 1 decimal.*

```dax
% Margen = DIVIDE ( [Margen Bruto], [Ventas Netas] )
```

### Unidades

*Formato: Entero con separador de miles.*

```dax
Unidades = SUM ( Ventas[Cantidad] )
```

### Pedidos

*Formato: Entero con separador de miles.*

```dax
Pedidos = DISTINCTCOUNT ( Ventas[PedidoID] )
```

### Líneas de Venta

*Formato: Entero con separador de miles.*

```dax
Líneas de Venta = COUNTROWS ( Ventas )
```

### Clientes Activos

*Formato: Entero con separador de miles.* Clientes con al menos una compra.

```dax
Clientes Activos = DISTINCTCOUNT ( Ventas[ClienteID] )
```

### Ticket Promedio

*Formato: Moneda $, 2 decimales.* Venta neta por pedido.

```dax
Ticket Promedio = DIVIDE ( [Ventas Netas], [Pedidos] )
```

### Unidades por Pedido

*Formato: Decimal, 2.*

```dax
Unidades por Pedido = DIVIDE ( [Unidades], [Pedidos] )
```

### Líneas por Pedido

*Formato: Decimal, 2.*

```dax
Líneas por Pedido = DIVIDE ( [Líneas de Venta], [Pedidos] )
```

### Precio Neto Promedio

*Formato: Moneda $, 2 decimales.*

```dax
Precio Neto Promedio = DIVIDE ( [Ventas Netas], [Unidades] )
```

### Venta por Cliente

*Formato: Moneda $, 2 decimales.*

```dax
Venta por Cliente = DIVIDE ( [Ventas Netas], [Clientes Activos] )
```

### Pedidos por Cliente

*Formato: Decimal, 2.*

```dax
Pedidos por Cliente = DIVIDE ( [Pedidos], [Clientes Activos] )
```

## 02 Comparación interanual

### Ventas AA

*Formato: Moneda $, sin decimales.* Mismo periodo del año anterior.

```dax
Ventas AA = CALCULATE ( [Ventas Netas], SAMEPERIODLASTYEAR ( Calendario[Fecha] ) )
```

### Variación Ventas AA

*Formato: Moneda $, sin decimales.*

```dax
Variación Ventas AA =
    IF (
        NOT ISBLANK ( [Ventas AA] ) && NOT ISBLANK ( [Ventas Netas] ),
        [Ventas Netas] - [Ventas AA]
    )
```

### % Crecimiento Ventas AA

*Formato: Porcentaje, 1 decimal.* En blanco si hay varios años a la vez (la comparación no tendría sentido).

```dax
% Crecimiento Ventas AA =
    IF (
        HASONEVALUE ( Calendario[Año] ),
        DIVIDE ( [Variación Ventas AA], [Ventas AA] )
    )
```

### Margen AA

*Formato: Moneda $, sin decimales.*

```dax
Margen AA = CALCULATE ( [Margen Bruto], SAMEPERIODLASTYEAR ( Calendario[Fecha] ) )
```

### % Crecimiento Margen AA

*Formato: Porcentaje, 1 decimal.*

```dax
% Crecimiento Margen AA =
    IF (
        HASONEVALUE ( Calendario[Año] ) && NOT ISBLANK ( [Margen Bruto] ),
        DIVIDE ( [Margen Bruto] - [Margen AA], [Margen AA] )
    )
```

### % Margen AA

*Formato: Porcentaje, 1 decimal.*

```dax
% Margen AA = CALCULATE ( [% Margen], SAMEPERIODLASTYEAR ( Calendario[Fecha] ) )
```

### Variación % Margen (pp)

*Formato: Personalizado: `+0.00 "pp";-0.00 "pp";0.00 "pp"`.* Diferencia en puntos porcentuales.

```dax
Variación % Margen (pp) =
    IF (
        HASONEVALUE ( Calendario[Año] ) && NOT ISBLANK ( [% Margen AA] ) && NOT ISBLANK ( [% Margen] ),
        ( [% Margen] - [% Margen AA] ) * 100
    )
```

### Pedidos AA

*Formato: Entero con separador de miles.*

```dax
Pedidos AA = CALCULATE ( [Pedidos], SAMEPERIODLASTYEAR ( Calendario[Fecha] ) )
```

### % Crecimiento Pedidos AA

*Formato: Porcentaje, 1 decimal.*

```dax
% Crecimiento Pedidos AA =
    IF (
        HASONEVALUE ( Calendario[Año] ) && NOT ISBLANK ( [Pedidos] ),
        DIVIDE ( [Pedidos] - [Pedidos AA], [Pedidos AA] )
    )
```

### Ticket Promedio AA

*Formato: Moneda $, 2 decimales.*

```dax
Ticket Promedio AA = CALCULATE ( [Ticket Promedio], SAMEPERIODLASTYEAR ( Calendario[Fecha] ) )
```

### % Crecimiento Ticket AA

*Formato: Porcentaje, 1 decimal.*

```dax
% Crecimiento Ticket AA =
    IF (
        HASONEVALUE ( Calendario[Año] ) && NOT ISBLANK ( [Ticket Promedio] ),
        DIVIDE ( [Ticket Promedio] - [Ticket Promedio AA], [Ticket Promedio AA] )
    )
```

### Clientes Activos AA

*Formato: Entero con separador de miles.*

```dax
Clientes Activos AA = CALCULATE ( [Clientes Activos], SAMEPERIODLASTYEAR ( Calendario[Fecha] ) )
```

### % Crecimiento Clientes AA

*Formato: Porcentaje, 1 decimal.*

```dax
% Crecimiento Clientes AA =
    IF (
        HASONEVALUE ( Calendario[Año] ) && NOT ISBLANK ( [Clientes Activos] ),
        DIVIDE ( [Clientes Activos] - [Clientes Activos AA], [Clientes Activos AA] )
    )
```

### Ventas Mes Anterior

*Formato: Moneda $, sin decimales.*

```dax
Ventas Mes Anterior = CALCULATE ( [Ventas Netas], DATEADD ( Calendario[Fecha], -1, MONTH ) )
```

### % Crecimiento Mensual

*Formato: Porcentaje, 1 decimal.* Usar con el mes en el eje.

```dax
% Crecimiento Mensual =
    IF (
        HASONEVALUE ( Calendario[Año Mes] ) && NOT ISBLANK ( [Ventas Netas] ),
        DIVIDE ( [Ventas Netas] - [Ventas Mes Anterior], [Ventas Mes Anterior] )
    )
```

## 03 Acumulados y tendencia

### Ventas YTD

*Formato: Moneda $, sin decimales.* Acumulado del año.

```dax
Ventas YTD = TOTALYTD ( [Ventas Netas], Calendario[Fecha] )
```

### Ventas YTD AA

*Formato: Moneda $, sin decimales.*

```dax
Ventas YTD AA = CALCULATE ( [Ventas YTD], SAMEPERIODLASTYEAR ( Calendario[Fecha] ) )
```

### % Crecimiento YTD

*Formato: Porcentaje, 1 decimal.*

```dax
% Crecimiento YTD =
    IF (
        HASONEVALUE ( Calendario[Año] ) && NOT ISBLANK ( [Ventas Netas] ),
        DIVIDE ( [Ventas YTD] - [Ventas YTD AA], [Ventas YTD AA] )
    )
```

### Margen YTD

*Formato: Moneda $, sin decimales.*

```dax
Margen YTD = TOTALYTD ( [Margen Bruto], Calendario[Fecha] )
```

### Margen YTD AA

*Formato: Moneda $, sin decimales.*

```dax
Margen YTD AA = CALCULATE ( [Margen YTD], SAMEPERIODLASTYEAR ( Calendario[Fecha] ) )
```

### % Crecimiento Margen YTD

*Formato: Porcentaje, 1 decimal.*

```dax
% Crecimiento Margen YTD =
    IF (
        HASONEVALUE ( Calendario[Año] ) && NOT ISBLANK ( [Margen Bruto] ),
        DIVIDE ( [Margen YTD] - [Margen YTD AA], [Margen YTD AA] )
    )
```

### Ventas QTD

*Formato: Moneda $, sin decimales.*

```dax
Ventas QTD = TOTALQTD ( [Ventas Netas], Calendario[Fecha] )
```

### Ventas MTD

*Formato: Moneda $, sin decimales.*

```dax
Ventas MTD = TOTALMTD ( [Ventas Netas], Calendario[Fecha] )
```

### Ventas Últimos 12 Meses

*Formato: Moneda $, sin decimales.*

```dax
Ventas Últimos 12 Meses =
    CALCULATE (
        [Ventas Netas],
        DATESINPERIOD ( Calendario[Fecha], MAX ( Calendario[Fecha] ), -12, MONTH )
    )
```

### Ventas Media Móvil 3M

*Formato: Moneda $, sin decimales.* Promedio mensual de los últimos 3 meses; usar con el mes en el eje.

```dax
Ventas Media Móvil 3M =
    VAR UltimaFecha = MAX ( Calendario[Fecha] )
    VAR Periodo = DATESINPERIOD ( Calendario[Fecha], UltimaFecha, -3, MONTH )
    VAR MesesConDatos =
        CALCULATE (
            COUNTROWS ( FILTER ( VALUES ( Calendario[Año Mes] ), NOT ISBLANK ( [Ventas Netas] ) ) ),
            Periodo
        )
    RETURN
        IF (
            MesesConDatos = 3 && NOT ISBLANK ( [Ventas Netas] ),
            DIVIDE ( CALCULATE ( [Ventas Netas], Periodo ), 3 )
        )
```

## 04 Participación

### % Part. del Total

*Formato: Porcentaje, 1 decimal.* Respecto al total visible (respeta segmentadores).

```dax
% Part. del Total = DIVIDE ( [Ventas Netas], CALCULATE ( [Ventas Netas], ALLSELECTED () ) )
```

### % Part. del Margen

*Formato: Porcentaje, 1 decimal.*

```dax
% Part. del Margen = DIVIDE ( [Margen Bruto], CALCULATE ( [Margen Bruto], ALLSELECTED () ) )
```

### % Part. Categoría

*Formato: Porcentaje, 1 decimal.*

```dax
% Part. Categoría = DIVIDE ( [Ventas Netas], CALCULATE ( [Ventas Netas], REMOVEFILTERS ( Productos ) ) )
```

### % Part. dentro de Categoría

*Formato: Porcentaje, 1 decimal.* Peso de un producto dentro de su categoría.

```dax
% Part. dentro de Categoría =
    DIVIDE (
        [Ventas Netas],
        CALCULATE ( [Ventas Netas], ALLEXCEPT ( Productos, Productos[Categoría] ) )
    )
```

### % Part. Región

*Formato: Porcentaje, 1 decimal.*

```dax
% Part. Región = DIVIDE ( [Ventas Netas], CALCULATE ( [Ventas Netas], REMOVEFILTERS ( Tiendas[Región] ) ) )
```

### % Part. Canal

*Formato: Porcentaje, 1 decimal.*

```dax
% Part. Canal = DIVIDE ( [Ventas Netas], CALCULATE ( [Ventas Netas], REMOVEFILTERS ( Tiendas[Canal] ) ) )
```

## 05 Top N

### Valor Top N

*Formato: Entero con separador de miles.* Valor elegido en el segmentador Top N.

```dax
Valor Top N = SELECTEDVALUE ( 'Top N'[Top N], 10 )
```

### Ranking Producto

*Formato: Entero con separador de miles.*

```dax
Ranking Producto =
    IF (
        HASONEVALUE ( Productos[Producto] ) && NOT ISBLANK ( [Ventas Netas] ),
        RANKX ( ALLSELECTED ( Productos ), [Ventas Netas], , DESC, DENSE )
    )
```

### Es Top N Producto

*Formato: Entero.* Filtro de nivel visual: es 1.

```dax
Es Top N Producto = IF ( NOT ISBLANK ( [Ranking Producto] ) && [Ranking Producto] <= [Valor Top N], 1, 0 )
```

### Ventas Top N Productos

*Formato: Moneda $, sin decimales.*

```dax
Ventas Top N Productos =
    VAR N = [Valor Top N]
    VAR Mejores = TOPN ( N, ALLSELECTED ( Productos ), [Ventas Netas], DESC )
    RETURN
        CALCULATE ( [Ventas Netas], KEEPFILTERS ( Mejores ) )
```

### % Concentración Top N Productos

*Formato: Porcentaje, 1 decimal.*

```dax
% Concentración Top N Productos =
    DIVIDE (
        [Ventas Top N Productos],
        CALCULATE ( [Ventas Netas], ALLSELECTED ( Productos ) )
    )
```

### Ranking Cliente

*Formato: Entero con separador de miles.* La tabla visual debe incluir ClienteID.

```dax
Ranking Cliente =
    IF (
        HASONEVALUE ( Clientes[ClienteID] ) && NOT ISBLANK ( [Ventas Netas] ),
        RANKX ( ALLSELECTED ( Clientes ), [Ventas Netas], , DESC, DENSE )
    )
```

### Es Top N Cliente

*Formato: Entero.*

```dax
Es Top N Cliente = IF ( NOT ISBLANK ( [Ranking Cliente] ) && [Ranking Cliente] <= [Valor Top N], 1, 0 )
```

### Ventas Top N Clientes

*Formato: Moneda $, sin decimales.*

```dax
Ventas Top N Clientes =
    VAR N = [Valor Top N]
    VAR Mejores = TOPN ( N, ALLSELECTED ( Clientes ), [Ventas Netas], DESC )
    RETURN
        CALCULATE ( [Ventas Netas], KEEPFILTERS ( Mejores ) )
```

### % Concentración Top N Clientes

*Formato: Porcentaje, 1 decimal.*

```dax
% Concentración Top N Clientes =
    DIVIDE (
        [Ventas Top N Clientes],
        CALCULATE ( [Ventas Netas], ALLSELECTED ( Clientes ) )
    )
```

## 06 Clientes

### Clientes Nuevos

*Formato: Entero con separador de miles.* Su primera compra observada cae dentro del periodo.

```dax
Clientes Nuevos =
    VAR Inicio = MIN ( Calendario[Fecha] )
    VAR Fin = MAX ( Calendario[Fecha] )
    RETURN
        CALCULATE (
            [Clientes Activos],
            KEEPFILTERS (
                FILTER (
                    ALL ( Clientes[Primera Compra] ),
                    Clientes[Primera Compra] >= Inicio && Clientes[Primera Compra] <= Fin
                )
            )
        )
```

### Clientes Recurrentes

*Formato: Entero con separador de miles.*

```dax
Clientes Recurrentes = [Clientes Activos] - [Clientes Nuevos]
```

### % Clientes Recurrentes

*Formato: Porcentaje, 1 decimal.*

```dax
% Clientes Recurrentes = DIVIDE ( [Clientes Recurrentes], [Clientes Activos] )
```

### Ventas Clientes Nuevos

*Formato: Moneda $, sin decimales.*

```dax
Ventas Clientes Nuevos =
    VAR Inicio = MIN ( Calendario[Fecha] )
    VAR Fin = MAX ( Calendario[Fecha] )
    RETURN
        CALCULATE (
            [Ventas Netas],
            KEEPFILTERS (
                FILTER (
                    ALL ( Clientes[Primera Compra] ),
                    Clientes[Primera Compra] >= Inicio && Clientes[Primera Compra] <= Fin
                )
            )
        )
```

### Ventas Clientes Recurrentes

*Formato: Moneda $, sin decimales.*

```dax
Ventas Clientes Recurrentes = [Ventas Netas] - [Ventas Clientes Nuevos]
```

### % Retención Cohorte

*Formato: Porcentaje, 1 decimal.* Matriz: filas Clientes[Cohorte], columnas Ventas[Meses desde Primera Compra]. Sin filtro de año.

```dax
% Retención Cohorte =
    VAR ClientesIniciales =
        CALCULATE ( [Clientes Activos], Ventas[Meses desde Primera Compra] = 0 )
    RETURN
        DIVIDE ( [Clientes Activos], ClientesIniciales )
```

### Total Clientes

*Formato: Entero con separador de miles.* Clientes registrados (hayan comprado o no).

```dax
Total Clientes = COUNTROWS ( Clientes )
```

### % Part. Clientes

*Formato: Porcentaje, 1 decimal.* Peso en número de clientes (para comparar con el peso en ventas por segmento RFM).

```dax
% Part. Clientes = DIVIDE ( [Total Clientes], CALCULATE ( [Total Clientes], ALLSELECTED ( Clientes ) ) )
```

## 07 Rentabilidad

### Líneas con Pérdida

*Formato: Entero con separador de miles.*

```dax
Líneas con Pérdida = IF ( NOT ISBLANK ( [Líneas de Venta] ), CALCULATE ( [Líneas de Venta], KEEPFILTERS ( Ventas[Margen] < 0 ) ) + 0 )
```

### % Líneas con Pérdida

*Formato: Porcentaje, 1 decimal.*

```dax
% Líneas con Pérdida = DIVIDE ( [Líneas con Pérdida], [Líneas de Venta] )
```

### Pérdida en Líneas Negativas

*Formato: Moneda $, sin decimales.*

```dax
Pérdida en Líneas Negativas = CALCULATE ( [Margen Bruto], KEEPFILTERS ( Ventas[Margen] < 0 ) )
```

### Ventas con Descuento

*Formato: Moneda $, sin decimales.*

```dax
Ventas con Descuento = CALCULATE ( [Ventas Netas], KEEPFILTERS ( Ventas[Descuento %] > 0 ) )
```

### % Ventas con Descuento

*Formato: Porcentaje, 1 decimal.*

```dax
% Ventas con Descuento = DIVIDE ( [Ventas con Descuento], [Ventas Netas] )
```

### Efecto Tasa Margen (pp)

*Formato: Personalizado: `+0.00 "pp";-0.00 "pp";0.00 "pp"`.* Parte del cambio de margen % debida a que cada categoría gana o pierde margen.

```dax
Efecto Tasa Margen (pp) =
    VAR TotalActual = CALCULATE ( [Ventas Netas], ALLSELECTED ( Productos ) )
    RETURN
        IF (
            HASONEVALUE ( Calendario[Año] ) && NOT ISBLANK ( [Ventas AA] ),
            100
                * SUMX (
                    VALUES ( Productos[Categoría] ),
                    DIVIDE ( [Ventas Netas], TotalActual ) * ( [% Margen] - [% Margen AA] )
                )
        )
```

### Efecto Mezcla Margen (pp)

*Formato: Personalizado: `+0.00 "pp";-0.00 "pp";0.00 "pp"`.* Parte del cambio debida al peso de cada categoría en las ventas.

```dax
Efecto Mezcla Margen (pp) =
    VAR TotalActual = CALCULATE ( [Ventas Netas], ALLSELECTED ( Productos ) )
    VAR TotalAnterior = CALCULATE ( [Ventas AA], ALLSELECTED ( Productos ) )
    RETURN
        IF (
            HASONEVALUE ( Calendario[Año] ) && NOT ISBLANK ( [Ventas AA] ),
            100
                * SUMX (
                    VALUES ( Productos[Categoría] ),
                    ( DIVIDE ( [Ventas Netas], TotalActual ) - DIVIDE ( [Ventas AA], TotalAnterior ) )
                        * [% Margen AA]
                )
        )
```

## 08 Metas

### Meta Ventas

*Formato: Moneda $, sin decimales.* SUPUESTO ilustrativo: crecer 10 % sobre el año anterior.

```dax
Meta Ventas = [Ventas AA] * 1.10
```

### % Cumplimiento Meta

*Formato: Porcentaje, 1 decimal.*

```dax
% Cumplimiento Meta = IF ( HASONEVALUE ( Calendario[Año] ), DIVIDE ( [Ventas Netas], [Meta Ventas] ) )
```

## 09 Pronóstico

### Real (serie pronóstico)

*Formato: Moneda $, sin decimales.*

```dax
Real (serie pronóstico) = SUM ( Pronostico[Ventas Reales] )
```

### Ventas Pronosticadas

*Formato: Moneda $, sin decimales.*

```dax
Ventas Pronosticadas = SUM ( Pronostico[Pronóstico] )
```

### Pronóstico Límite Inferior

*Formato: Moneda $, sin decimales.*

```dax
Pronóstico Límite Inferior = SUM ( Pronostico[Límite Inferior] )
```

### Pronóstico Límite Superior

*Formato: Moneda $, sin decimales.*

```dax
Pronóstico Límite Superior = SUM ( Pronostico[Límite Superior] )
```

## 10 Formato y textos

### Color Crecimiento Ventas

*Formato: Texto.* Formato condicional > Valor del campo.

```dax
Color Crecimiento Ventas = IF ( [% Crecimiento Ventas AA] >= 0, "#006300", "#D03B3B" )
```

### Color Variación Margen

*Formato: Texto.*

```dax
Color Variación Margen = IF ( [Variación % Margen (pp)] >= 0, "#006300", "#D03B3B" )
```

### Color Margen

*Formato: Texto.* Rojo < 15 %, ámbar < 25 %, verde en adelante.

```dax
Color Margen =
    SWITCH (
        TRUE (),
        ISBLANK ( [% Margen] ), BLANK (),
        [% Margen] < 0.15, "#D03B3B",
        [% Margen] < 0.25, "#EDA100",
        "#006300"
    )
```

### Texto Crecimiento Ventas

*Formato: Texto.*

```dax
Texto Crecimiento Ventas =
    VAR Crecimiento = [% Crecimiento Ventas AA]
    RETURN
        IF (
            ISBLANK ( Crecimiento ),
            "Sin año de comparación",
            IF ( Crecimiento >= 0, "▲ ", "▼ " )
                & FORMAT ( ABS ( Crecimiento ), "0.0 %", "en-US" ) & " vs año anterior"
        )
```

### Texto Variación Margen

*Formato: Texto.*

```dax
Texto Variación Margen =
    VAR Cambio = [Variación % Margen (pp)]
    RETURN
        IF (
            ISBLANK ( Cambio ),
            "Sin año de comparación",
            IF ( Cambio >= 0, "▲ ", "▼ " ) & FORMAT ( ABS ( Cambio ), "0.00", "en-US" ) & " pp vs año anterior"
        )
```

### Texto Crecimiento Margen

*Formato: Texto.*

```dax
Texto Crecimiento Margen =
    VAR Crecimiento = [% Crecimiento Margen AA]
    RETURN
        IF (
            ISBLANK ( Crecimiento ),
            "Sin año de comparación",
            IF ( Crecimiento >= 0, "▲ ", "▼ " )
                & FORMAT ( ABS ( Crecimiento ), "0.0 %", "en-US" ) & " vs año anterior"
        )
```

### Texto Crecimiento Pedidos

*Formato: Texto.*

```dax
Texto Crecimiento Pedidos =
    VAR Crecimiento = [% Crecimiento Pedidos AA]
    RETURN
        IF (
            ISBLANK ( Crecimiento ),
            "Sin año de comparación",
            IF ( Crecimiento >= 0, "▲ ", "▼ " )
                & FORMAT ( ABS ( Crecimiento ), "0.0 %", "en-US" ) & " vs año anterior"
        )
```

### Texto Crecimiento Ticket

*Formato: Texto.*

```dax
Texto Crecimiento Ticket =
    VAR Crecimiento = [% Crecimiento Ticket AA]
    RETURN
        IF (
            ISBLANK ( Crecimiento ),
            "Sin año de comparación",
            IF ( Crecimiento >= 0, "▲ ", "▼ " )
                & FORMAT ( ABS ( Crecimiento ), "0.0 %", "en-US" ) & " vs año anterior"
        )
```

### Título Periodo

*Formato: Texto.*

```dax
Título Periodo =
    "Resultados "
        & IF (
            HASONEVALUE ( Calendario[Año] ),
            FORMAT ( SELECTEDVALUE ( Calendario[Año] ), "0" ),
            "2023-2025"
        )
```

### Texto Última Fecha

*Formato: Texto.*

```dax
Texto Última Fecha = "Datos hasta " & FORMAT ( CALCULATE ( MAX ( Ventas[Fecha] ), REMOVEFILTERS () ), "dd/mm/yyyy" )
```

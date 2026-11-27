# Guía paso a paso: armar el .pbix en Power BI Desktop

**El informe ya está construido:** [`NovaMarket.pbix`](NovaMarket.pbix). Esta guía sirve para reconstruirlo a mano,
entender cada pieza o corregirla. Tiempo estimado: 2 a 4 horas.

> Las consultas Power Query, el modelo, las medidas y el tema se probaron en Power BI Desktop 2.149. El **armado
> manual clic a clic de esta guía no se probó**, y los nombres de menús pueden cambiar entre versiones. Comprueba el
> resultado con [`valores_de_control.md`](valores_de_control.md).

## 0. Preparación

1. Instala o actualiza **Power BI Desktop** (una versión reciente, con *Vista de consultas DAX*).
2. Descomprime el ZIP en una ruta **corta**, idealmente `C:\` (queda `C:\bi-ventas-powerbi\`).
3. Los CSV limpios ya vienen en `data\clean\`. No necesitas Python para armar el informe.
4. No tengas esos CSV abiertos en Excel mientras cargas.

## 1. Ajustes iniciales

Abre un informe en blanco y ve a *Archivo > Opciones y configuración > Opciones*:

* **Archivo actual > Carga de datos:** desmarca **Fecha y hora automáticas** y
  **Detectar automáticamente relaciones nuevas después de cargar los datos**.

## 2. Crear el parámetro de ruta

1. *Inicio > Transformar datos* (se abre Power Query).
2. *Inicio > Administrar parámetros > Nuevo parámetro*.
3. Nombre `RutaDatos`, tipo **Texto**, valor actual: `C:\bi-ventas-powerbi\data\clean\`
4. **La barra `\` final es obligatoria.**

## 3. Crear las consultas

Repite para `Calendario`, `Clientes`, `Productos`, `Tiendas`, `Ventas` y `Pronostico`:

1. *Inicio > Nuevo origen > Consulta en blanco*.
2. *Inicio > Editor avanzado*.
3. Borra todo, pega el contenido de `powerbi\power_query\<Tabla>.pq` y pulsa *Listo*.
4. Cambia el nombre de la consulta **exactamente** al de la tabla.

Si aparece un aviso de niveles de privacidad, mira *Solución de problemas*. Termina con **Cerrar y aplicar**.

**Control de filas** (en la vista de tabla): Ventas 80,405 · Clientes 4,200 · Calendario 1,096 ·
Productos 164 · Tiendas 17 · Pronostico 18.

## 4. Marcar la tabla de fechas y ordenar columnas

1. Selecciona `Calendario` > *Herramientas de tablas > Marcar como tabla de fechas* > columna `Fecha`.
2. Aplica *Herramientas de columnas > Ordenar por columna* según
   [`01_modelo_datos.md`](01_modelo_datos.md#configuración-obligatoria).

## 5. Relaciones

En la **Vista de modelo**, arrastra cada clave de `Ventas` sobre la de su dimensión (4 relaciones,
tabla en [`01_modelo_datos.md`](01_modelo_datos.md#relaciones)). Verifica *Varios a uno* y dirección de filtro **Única**.

## 6. Objetos auxiliares

*Modelado > Nueva tabla* (una vez por cada una):

```dax
_Medidas = { BLANK () }
```

```dax
Top N = SELECTCOLUMNS ( GENERATESERIES ( 5, 25, 5 ), "Top N", [Value] )
```

Selecciona la tabla `Ventas` > *Nueva columna*:

```dax
Meses desde Primera Compra = DATEDIFF ( RELATED ( Clientes[Primera Compra] ), Ventas[Fecha], MONTH )
```

## 7. Medidas (todas a la vez)

1. Abre la **Vista de consultas DAX** (icono en la barra izquierda).
2. En una consulta nueva, pega todo [`medidas.dax`](medidas.dax).
3. Pulsa el enlace que aparece sobre `DEFINE` para **actualizar el modelo / agregar las medidas**.
4. Pulsa *Ejecutar*: la tabla de resultados debe mostrar Ventas Netas ≈ 10,712,292.
5. Vuelve a la vista de informe. En `_Medidas`, oculta la columna `Value`; el icono de la tabla cambia a
   calculadora (si no cambia, cierra y vuelve a abrir el panel de datos).

La vista de consultas **no asigna formatos ni carpetas**. En la **Vista de modelo**, selecciona varias medidas con
`Ctrl` y define *Formato* y *Carpeta para mostrar* según los grupos de [`02_medidas_dax.md`](02_medidas_dax.md).

Alternativa: crear las medidas una por una con *Nueva medida*, copiando desde `02_medidas_dax.md`.

## 8. Comprobar antes de diseñar

Crea una página temporal y compara al menos las filas 1 a 16 de
[`valores_de_control.md`](valores_de_control.md). Si algo no coincide, resuélvelo antes de seguir.

## 9. Tema

*Vista > Temas > Examinar temas* > `powerbi\tema_novamarket.json`.

## 10. Construir las páginas

Sigue [`03_diseno_dashboard.md`](03_diseno_dashboard.md). Orden recomendado por visual:

1. Inserta el visual y arrastra los campos.
2. *Formato > General > Propiedades:* escribe X, Y, Ancho y Alto.
3. Cambia el título.
4. Aplica los filtros de visual y el formato condicional.

**Formato condicional por valor de campo:** en la propiedad de color pulsa **fx** > *Estilo de formato:
Valor de campo* > elige la medida de color.

**Editar interacciones:** selecciona el segmentador > pestaña *Formato > Editar interacciones* > en el visual que
no debe filtrarse elige *Ninguna*. Vuelve a pulsar el botón para salir.

**Sincronizar el año:** selecciona el segmentador > *Ver > Sincronizar segmentaciones* > marca las páginas 1 a 5.

**Obtención de detalles (página 6):** arrastra `Productos[Producto]` al área *Obtención de detalles* de la página,
y después oculta la página (clic derecho en la pestaña > *Ocultar*). Para usarla: clic derecho sobre un
producto > *Obtener detalles*.

## 11. Guardar y mostrar

1. *Archivo > Guardar como* → `powerbi\NovaMarket.pbix`.
2. Toma capturas reales de cada página y guárdalas en `docs\img\` (por ejemplo `pbi_01_resumen.png`).
3. Añádelas al `README.md`. Sustituyen a las capturas actuales.

---

## Solución de problemas

| Síntoma | Causa probable y solución |
|---|---|
| `DataSource.Error: no se encuentra el archivo` | `RutaDatos` mal escrita o **sin la barra final**. |
| `El proceso no puede obtener acceso al archivo` | El CSV está abierto en otro programa. Ciérralo. |
| `Expression.Error: no se reconoce el nombre RutaDatos` | Falta crear el parámetro o su nombre tiene otra grafía. |
| `Formula.Firewall: la consulta hace referencia a otras consultas...` | *Opciones > Archivo actual > Privacidad > Omitir los niveles de privacidad* (aceptable aquí: solo son CSV locales) y actualiza. |
| Importes 100 veces más grandes o con error de conversión | Se cambió el tipo con la configuración regional local. Conserva el `"en-US"` del paso `Tipos` y borra los pasos *Tipo cambiado* que se hayan añadido solos. |
| Acentos dañados (`TecnologÃ­a`) | Falta `Encoding = 65001` en `Csv.Document`. |
| Error de sintaxis en DAX en la primera coma | Tu equipo usa `;` como separador. En *Opciones > Global > Configuración regional*, elige los separadores DAX estándar (coma). |
| No aparece la Vista de consultas DAX o el enlace para actualizar el modelo | Actualiza Power BI Desktop o crea las medidas una a una. |
| `No se encuentra la tabla '_Medidas'` o la columna `Primera Compra` | Faltan los objetos del paso 6, o las consultas no tienen los nombres exactos. |
| `Ventas AA`, `YTD` o media móvil en blanco o incorrectas | `Calendario` no está marcada como tabla de fechas, la relación no es por `Fecha`, o usaste la fecha de `Ventas` en el eje. Usa siempre columnas de `Calendario`. |
| `Ventas AA` en blanco para 2023 | Es correcto: no hay datos de 2022. |
| `% Crecimiento...` en blanco | Es intencional sin **un único** año seleccionado. |
| Meses en orden alfabético | Falta *Ordenar por columna*. |
| Aparece "dependencia circular" | No crees `Primera Compra` como columna calculada: ya viene de `cliente_rfm.csv`. |
| No se puede crear la relación o sale *varios a varios* | La columna del lado "uno" tiene duplicados o tipo distinto. Revisa que la consulta se pegó completa. |
| El ranking muestra siempre 1 o sale en blanco | La tabla debe incluir `Productos[Producto]` (o `Clientes[ClienteID]`), tomados de la dimensión. |
| El filtro Top N no hace nada | El filtro es de **nivel visual**: `Es Top N Producto` *es* `1`, y pulsa *Aplicar filtro*. |
| La tabla de mejores clientes tarda mucho (posible: ordena 4,200 clientes) | Quita el filtro `Es Top N Cliente` y usa *Tipo de filtro: N superiores* sobre `ClienteID`, por valor `[Ventas Netas]` (N fijo, sin parámetro). |
| El segmentador Top N no cambia nada | Debe usar `'Top N'[Top N]` con selección única. |
| El eje del pronóstico muestra Año/Trimestre | En el eje, cambia *Jerarquía de fechas* por el campo `Mes Pronóstico`. |
| La matriz de cohortes muestra más de 100 % o queda vacía | Quita el filtro de Año de ese visual (edita interacciones). |
| El tema no se importa | Actualiza Power BI Desktop. Como alternativa, copia los colores de `paleta_colores.md` en *Personalizar tema actual*. |

Si un error persiste, anota el mensaje exacto, la medida o consulta y tu versión de Power BI Desktop
(*Archivo > Ayuda > Acerca de*).

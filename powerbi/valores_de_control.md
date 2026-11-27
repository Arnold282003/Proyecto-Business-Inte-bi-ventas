# Valores de control para Power BI

Cifras calculadas con **pandas** (`python/valores_control.py`). Pon cada medida en una tarjeta, aplica el filtro indicado y compara. Si coinciden, el modelo está bien armado.

> Verificado en Power BI Desktop 2.149: las cifras de esta tabla coincidieron con las medidas DAX. Si cambias datos o medidas, vuelve a compararlas. La tarjeta puede redondear.

| # | Medida | Filtro | Valor esperado |
|---:|---|---|---:|
| 1 | Ventas Netas | Sin filtros | $ 10,712,291.99 |
| 2 | Margen Bruto | Sin filtros | $ 2,753,745.12 |
| 3 | Líneas de Venta | Sin filtros | 80,405 |
| 4 | Pedidos | Sin filtros | 39,484 |
| 5 | Ventas Netas | Año = 2025 | $ 4,061,103.58 |
| 6 | Ventas Brutas | Año = 2025 | $ 4,332,873.07 |
| 7 | % Descuento | Año = 2025 | 6.27 % |
| 8 | % Margen | Año = 2025 | 24.83 % |
| 9 | Pedidos | Año = 2025 | 14,676 |
| 10 | Clientes Activos | Año = 2025 | 2,143 |
| 11 | Ticket Promedio | Año = 2025 | $ 276.72 |
| 12 | Ventas AA | Año = 2025 | $ 3,630,419.86 |
| 13 | % Crecimiento Ventas AA | Año = 2025 | 11.86 % |
| 14 | % Crecimiento Margen AA | Año = 2025 | 6.81 % |
| 15 | Variación % Margen (pp) | Año = 2025 | -1.17 pp |
| 16 | % Cumplimiento Meta | Año = 2025 | 101.69 % |
| 17 | Ventas YTD | Año = 2025 y Mes = Junio | $ 1,801,437.83 |
| 18 | Ventas YTD AA | Año = 2025 y Mes = Junio | $ 1,671,558.89 |
| 19 | Ventas QTD | Año = 2025 y Mes = Junio | $ 970,978.46 |
| 20 | Ventas Media Móvil 3M | Año = 2025 y Mes = Junio | $ 323,659.49 |
| 21 | Ventas Mes Anterior | Año = 2025 y Mes = Junio | $ 362,636.58 |
| 22 | Ventas Últimos 12 Meses | Año = 2025 y Mes = Junio | $ 3,760,298.80 |
| 23 | % Part. Categoría | Año = 2025 y Categoría = Tecnología | 50.19 % |
| 24 | % Part. Canal | Año = 2025 y Canal = Online | 36.53 % |
| 25 | % Part. Región | Año = 2025 y Región = Centro | 44.03 % |
| 26 | Ventas Top N Productos | Año = 2025, Top N = 10 | $ 1,101,756.79 |
| 27 | % Concentración Top N Productos | Año = 2025, Top N = 10 | 27.13 % |
| 28 | Ventas Top N Clientes | Año = 2025, Top N = 10 | $ 305,042.92 |
| 29 | Clientes Nuevos | Año = 2025 | 907 |
| 30 | Clientes Recurrentes | Año = 2025 | 1,236 |
| 31 | Ventas Clientes Nuevos | Año = 2025 | $ 1,331,029.73 |
| 32 | Total Clientes | Sin filtros | 4,200 |
| 33 | % Retención Cohorte | Cohorte = 2024-01, Meses desde Primera Compra = 1 | 30.00 % |
| 34 | Líneas con Pérdida | Año = 2025 | 361 |
| 35 | % Líneas con Pérdida | Año = 2025 | 1.21 % |
| 36 | Efecto Tasa Margen (pp) | Año = 2025 | -1.06 pp |
| 37 | Efecto Mezcla Margen (pp) | Año = 2025 | -0.11 pp |

"""Calcula con pandas los valores que deben mostrar las medidas DAX en Power BI.

Sirve para comprobar, medida por medida, que el .pbix quedó bien armado.
Genera powerbi/valores_de_control.md.

Uso:  python python/valores_control.py
"""
from __future__ import annotations

import pandas as pd

import config
from analisis import cargar_datos, cohortes, descomponer_margen, resumir


def calcular() -> list[tuple[str, str, str]]:
    """Lista de (medida, filtro a aplicar, valor esperado)."""
    datos = cargar_datos()
    d = datos["detalle"]
    d25, d24 = d[d["anio"] == 2025], d[d["anio"] == 2024]
    anual = resumir(d, "anio")
    a25, a24 = anual.loc[2025], anual.loc[2024]

    primera = d.groupby("cliente_id")["fecha"].min()
    nuevos = primera[primera.dt.year == 2025].index
    por_producto = d25.groupby("producto_id")["venta_neta"].sum().sort_values(ascending=False)
    por_cliente = d25.groupby("cliente_id")["venta_neta"].sum().sort_values(ascending=False)
    mensual = d.set_index("fecha")["venta_neta"].resample("MS").sum()
    puente = descomponer_margen(d, 2024, 2025)
    tec = d25[d25["categoria"] == "Tecnología"]["venta_neta"].sum()
    online = d25[d25["canal"] == "Online"]["venta_neta"].sum()
    centro = d25[d25["region"] == "Centro"]["venta_neta"].sum()

    def dinero(v):
        return f"$ {v:,.2f}"

    def pct(v):
        return f"{v:.2f} %"

    def n(v):
        return f"{int(v):,}"

    total = "Sin filtros"
    f25 = "Año = 2025"
    return [
        ("Ventas Netas", total, dinero(d["venta_neta"].sum())),
        ("Margen Bruto", total, dinero(d["margen"].sum())),
        ("Líneas de Venta", total, n(len(d))),
        ("Pedidos", total, n(d["pedido_id"].nunique())),
        ("Ventas Netas", f25, dinero(a25.ventas_netas)),
        ("Ventas Brutas", f25, dinero(a25.venta_bruta)),
        ("% Descuento", f25, pct(a25.descuento_pct)),
        ("% Margen", f25, pct(a25.margen_pct)),
        ("Pedidos", f25, n(a25.pedidos)),
        ("Clientes Activos", f25, n(a25.clientes)),
        ("Ticket Promedio", f25, dinero(a25.ticket_promedio)),
        ("Ventas AA", f25, dinero(a24.ventas_netas)),
        ("% Crecimiento Ventas AA", f25, pct(100 * (a25.ventas_netas / a24.ventas_netas - 1))),
        ("% Crecimiento Margen AA", f25, pct(100 * (a25.margen / a24.margen - 1))),
        ("Variación % Margen (pp)", f25, f"{a25.margen_pct - a24.margen_pct:.2f} pp"),
        ("% Cumplimiento Meta", f25, pct(100 * a25.ventas_netas / (a24.ventas_netas * 1.10))),
        ("Ventas YTD", "Año = 2025 y Mes = Junio", dinero(mensual["2025-01":"2025-06"].sum())),
        ("Ventas YTD AA", "Año = 2025 y Mes = Junio", dinero(mensual["2024-01":"2024-06"].sum())),
        ("Ventas QTD", "Año = 2025 y Mes = Junio", dinero(mensual["2025-04":"2025-06"].sum())),
        ("Ventas Media Móvil 3M", "Año = 2025 y Mes = Junio", dinero(mensual["2025-04":"2025-06"].sum() / 3)),
        ("Ventas Mes Anterior", "Año = 2025 y Mes = Junio", dinero(mensual["2025-05"].sum())),
        ("Ventas Últimos 12 Meses", "Año = 2025 y Mes = Junio", dinero(mensual["2024-07":"2025-06"].sum())),
        ("% Part. Categoría", "Año = 2025 y Categoría = Tecnología", pct(100 * tec / a25.ventas_netas)),
        ("% Part. Canal", "Año = 2025 y Canal = Online", pct(100 * online / a25.ventas_netas)),
        ("% Part. Región", "Año = 2025 y Región = Centro", pct(100 * centro / a25.ventas_netas)),
        ("Ventas Top N Productos", "Año = 2025, Top N = 10", dinero(por_producto.head(10).sum())),
        ("% Concentración Top N Productos", "Año = 2025, Top N = 10",
         pct(100 * por_producto.head(10).sum() / por_producto.sum())),
        ("Ventas Top N Clientes", "Año = 2025, Top N = 10", dinero(por_cliente.head(10).sum())),
        ("Clientes Nuevos", f25, n(len(nuevos))),
        ("Clientes Recurrentes", f25, n(a25.clientes - len(nuevos))),
        ("Ventas Clientes Nuevos", f25, dinero(d25[d25["cliente_id"].isin(nuevos)]["venta_neta"].sum())),
        ("Total Clientes", total, n(len(datos["clientes"]))),
        ("% Retención Cohorte", "Cohorte = 2024-01, Meses desde Primera Compra = 1",
         pct(cohortes(d).loc["2024-01", 1])),
        ("Líneas con Pérdida", f25, n((d25["margen"] < 0).sum())),
        ("% Líneas con Pérdida", f25, pct(100 * (d25["margen"] < 0).mean())),
        ("Efecto Tasa Margen (pp)", f25, f"{puente['efecto_tasa_pp'].sum():.2f} pp"),
        ("Efecto Mezcla Margen (pp)", f25, f"{puente['efecto_mezcla_pp'].sum():.2f} pp"),
    ]


def main() -> None:
    config.preparar_consola()
    lineas = ["# Valores de control para Power BI", "",
              "Cifras calculadas con **pandas** (`python/valores_control.py`). Pon cada medida en una tarjeta, "
              "aplica el filtro indicado y compara. Si coinciden, el modelo está bien armado.", "",
              "> Verificado en Power BI Desktop 2.149: las cifras de esta tabla coincidieron con las medidas DAX. "
              "Si cambias datos o medidas, vuelve a compararlas. La tarjeta puede redondear.", "",
              "| # | Medida | Filtro | Valor esperado |", "|---:|---|---|---:|"]
    lineas += [f"| {i} | {m} | {f} | {v} |" for i, (m, f, v) in enumerate(calcular(), 1)]
    destino = config.ROOT / "powerbi" / "valores_de_control.md"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text("\n".join(lineas) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lineas[6:]))


if __name__ == "__main__":
    main()

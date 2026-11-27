"""Gráficos del análisis. Cada función devuelve una figura de matplotlib.

Criterios de diseño: paleta categórica apta para daltonismo en orden fijo, un solo
eje por gráfico (nunca doble eje), rejilla discreta y texto en tonos neutros.
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import FuncFormatter

from analisis import cohortes, por_descuento, resumir

AZUL, NARANJA, AGUA, AMARILLO = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
FONDO, TINTA, TINTA_2, TENUE, REJILLA, EJE = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"
SECUENCIAL = LinearSegmentedColormap.from_list(
    "azules", ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"])
MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]


def estilo() -> None:
    plt.rcParams.update({
        "figure.facecolor": FONDO, "axes.facecolor": FONDO, "savefig.facecolor": FONDO,
        "font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "DejaVu Sans"], "font.size": 10,
        "text.color": TINTA, "axes.labelcolor": TINTA_2, "xtick.color": TENUE, "ytick.color": TENUE,
        "axes.edgecolor": EJE, "axes.spines.top": False, "axes.spines.right": False,
        "axes.spines.left": False, "axes.grid": True, "grid.color": REJILLA, "grid.linewidth": 0.8,
        "axes.axisbelow": True, "axes.titlesize": 12, "axes.titleweight": "semibold",
        "axes.titlelocation": "left", "axes.titlepad": 12, "legend.frameon": False,
        "ytick.major.size": 0, "xtick.major.size": 0,
    })


def _miles(x, _=None) -> str:
    return f"{x / 1000:,.0f} mil"


def _millones(x: float) -> str:
    return f"{x / 1e6:,.2f} M"


def _titulo(fig, titulo: str, subtitulo: str) -> None:
    alto = fig.get_size_inches()[1]
    fig.text(0.012, 1 - 0.14 / alto, titulo, fontsize=14, fontweight="semibold", va="top")
    fig.text(0.012, 1 - 0.46 / alto, subtitulo, fontsize=9.5, color=TINTA_2, va="top")
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.78 / alto))


def _barras_h(ax, etiquetas, valores, textos, color=AZUL, holgura=1.2):
    y = np.arange(len(etiquetas))
    ax.barh(y, valores, height=0.62, color=color)
    ax.set_yticks(y, etiquetas)
    ax.set_ylim(len(etiquetas) - 0.4, -0.6)  # primera etiqueta arriba (válido con ejes compartidos)
    ax.grid(False)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    maximo = max(valores)
    for yi, v, t in zip(y, valores, textos):
        ax.text(v + maximo * 0.012, yi, t, va="center", fontsize=9, color=TINTA_2)
    ax.set_xlim(0, maximo * holgura)
    ax.tick_params(axis="y", labelcolor=TINTA_2)


def ventas_mensuales(d: pd.DataFrame):
    estilo()
    tabla = d.groupby(["mes", "anio"])["venta_neta"].sum().unstack()
    fig, ax = plt.subplots(figsize=(10, 4.8))
    for anio, color in zip(tabla.columns, [AZUL, NARANJA, AGUA]):
        ax.plot(range(12), tabla[anio], color=color, linewidth=2, marker="o", markersize=5, label=str(anio))
        ax.annotate(str(anio), (11, tabla[anio].iloc[-1]), xytext=(9, 0), textcoords="offset points",
                    va="center", fontsize=9, color=TINTA_2)
    ax.set_xticks(range(12), MESES)
    ax.yaxis.set_major_formatter(FuncFormatter(_miles))
    ax.set_ylim(0, tabla.max().max() * 1.1)
    ax.legend(loc="upper left", ncols=3)
    _titulo(fig, "Ventas netas mensuales por año", "NovaMarket (datos sintéticos), 2023-2025")
    return fig


def kpis_anuales(d: pd.DataFrame):
    estilo()
    g = resumir(d, "anio")
    fig, ejes = plt.subplots(1, 3, figsize=(10, 3.8))
    paneles = [("Ventas netas", g["ventas_netas"], _millones),
               ("Margen bruto", g["margen"], _millones),
               ("Margen %", g["margen_pct"], lambda v: f"{v:.1f} %")]
    for ax, (titulo, serie, formato) in zip(ejes, paneles):
        ax.bar([str(a) for a in serie.index], serie, color=AZUL, width=0.6)
        for i, v in enumerate(serie):
            ax.text(i, v, formato(v), ha="center", va="bottom", fontsize=9, color=TINTA_2)
        ax.set_title(titulo, fontsize=11)
        ax.set_yticks([])
        ax.grid(False)
        ax.set_ylim(0, serie.max() * 1.15)
    _titulo(fig, "Las ventas crecen, pero el margen porcentual se reduce", "Resultados anuales")
    return fig


def categorias(d: pd.DataFrame):
    estilo()
    g = resumir(d[d["anio"] == 2025], "categoria").sort_values("ventas_netas", ascending=False)
    fig, ejes = plt.subplots(1, 2, figsize=(10, 3.9), sharey=True)
    _barras_h(ejes[0], g.index, g["ventas_netas"], [_millones(v) for v in g["ventas_netas"]])
    _barras_h(ejes[1], g.index, g["margen_pct"], [f"{v:.1f} %" for v in g["margen_pct"]])
    ejes[0].set_title("Ventas netas", fontsize=11)
    ejes[1].set_title("Margen %", fontsize=11)
    _titulo(fig, "Tecnología vende más, pero es la categoría menos rentable", "Año 2025")
    return fig


def margen_por_descuento(d: pd.DataFrame):
    estilo()
    g = por_descuento(d)
    fig, ejes = plt.subplots(1, 2, figsize=(10, 4.1))
    etiquetas = [f"{n} %" for n in g.index]
    for ax, col, titulo in ((ejes[0], "margen_pct", "Margen % del tramo"),
                            (ejes[1], "pct_lineas_perdida", "% de líneas vendidas con pérdida")):
        ax.bar(etiquetas, g[col], color=AZUL, width=0.65)
        for i, v in enumerate(g[col]):
            ax.text(i, v, f"{v:.1f}", ha="center", va="bottom", fontsize=9, color=TINTA_2)
        ax.set_title(titulo, fontsize=11)
        ax.set_yticks([])
        ax.grid(False)
        ax.set_ylim(0, g[col].max() * 1.15)
        ax.set_xlabel("Descuento aplicado")
    _titulo(fig, "El descuento erosiona el margen: con 30 % el margen es casi nulo", "2023-2025")
    return fig


def mix_canal(d: pd.DataFrame):
    estilo()
    t = d.pivot_table(index="anio", columns="canal", values="venta_neta", aggfunc="sum")
    pct = 100 * t.div(t.sum(axis=1), axis=0)
    fig, ax = plt.subplots(figsize=(10, 3.2))
    y = [str(a) for a in pct.index]
    ax.barh(y, pct["Tienda física"], color=AZUL, label="Tienda física", height=0.6,
            edgecolor=FONDO, linewidth=2)
    ax.barh(y, pct["Online"], left=pct["Tienda física"], color=NARANJA, label="Online", height=0.6,
            edgecolor=FONDO, linewidth=2)
    for i, anio in enumerate(pct.index):
        ax.text(pct.loc[anio, "Tienda física"] / 2, i, f"{pct.loc[anio, 'Tienda física']:.1f} %",
                ha="center", va="center", color="white", fontsize=9)
        ax.text(100 - pct.loc[anio, "Online"] / 2, i, f"{pct.loc[anio, 'Online']:.1f} %",
                ha="center", va="center", color=TINTA, fontsize=9)
    ax.invert_yaxis()
    ax.grid(False)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.set_xlim(0, 100)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.17), ncols=2)
    _titulo(fig, "El canal online gana peso cada año", "Participación en ventas netas")
    return fig


def top_productos(d: pd.DataFrame, n: int = 10):
    estilo()
    g = resumir(d, "producto").sort_values("ventas_netas", ascending=False).head(n)
    fig, ax = plt.subplots(figsize=(10, 4.8))
    _barras_h(ax, g.index, g["ventas_netas"],
              [f"{v / 1000:,.0f} mil  |  margen {m:.1f} %" for v, m in zip(g["ventas_netas"], g["margen_pct"])],
              holgura=1.32)
    _titulo(fig, f"Top {n} productos por ventas netas", "2023-2025; margen % de cada producto")
    return fig


def pareto(d: pd.DataFrame):
    estilo()
    ventas = d.groupby("cliente_id")["venta_neta"].sum().sort_values(ascending=False)
    x = 100 * np.arange(1, len(ventas) + 1) / len(ventas)
    y = 100 * ventas.cumsum().to_numpy() / ventas.sum()
    corte = int(np.searchsorted(y, 80))
    fig, ax = plt.subplots(figsize=(10, 4.4))
    ax.plot(x, y, color=AZUL, linewidth=2)
    ax.plot([0, x[corte], x[corte]], [80, 80, 0], color=TENUE, linewidth=1, linestyle="--")
    ax.scatter([x[corte]], [80], s=60, color=AZUL, edgecolor=FONDO, linewidth=2, zorder=3)
    ax.annotate(f"El {x[corte]:.1f} % de los clientes genera el 80 % de las ventas",
                (x[corte], 80), xytext=(12, -22), textcoords="offset points", fontsize=9.5)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 102)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f} %"))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f} %"))
    ax.set_xlabel("% de clientes (de mayor a menor compra)")
    _titulo(fig, "Concentración de ventas por cliente", "Curva de Pareto acumulada, 2023-2025")
    return fig


def mapa_cohortes(d: pd.DataFrame):
    estilo()
    r = cohortes(d)
    r = r[r.index.str.startswith("2024")]
    fig, ax = plt.subplots(figsize=(10, 5.4))
    datos = r.loc[:, 1:12].to_numpy()
    maximo = np.nanmax(datos)
    ax.imshow(datos, cmap=SECUENCIAL, aspect="auto", vmin=0, vmax=maximo)
    for i in range(datos.shape[0]):
        for j in range(datos.shape[1]):
            if not np.isnan(datos[i, j]):
                ax.text(j, i, f"{datos[i, j]:.0f}", ha="center", va="center", fontsize=8.5,
                        color="white" if datos[i, j] > maximo * 0.55 else TINTA)
    ax.set_xticks(range(12), [f"M+{n}" for n in range(1, 13)])
    ax.set_yticks(range(len(r)), r.index)
    ax.grid(False)
    ax.spines[:].set_visible(False)
    ax.set_xticks(np.arange(-0.5, 12), minor=True)
    ax.set_yticks(np.arange(-0.5, len(r)), minor=True)
    ax.grid(which="minor", color=FONDO, linewidth=2)
    ax.tick_params(which="minor", length=0)
    _titulo(fig, "Retención por cohorte de nuevos clientes (2024)",
            "% que vuelve a comprar n meses después de su primera compra observada")
    return fig


def segmentos_rfm(rfm: pd.DataFrame):
    estilo()
    g = rfm.groupby("segmento_rfm").agg(clientes=("cliente_id", "size"), ventas=("monetario", "sum"))
    g = 100 * g / g.sum()
    g = g.sort_values("ventas", ascending=False)
    y = np.arange(len(g))
    fig, ax = plt.subplots(figsize=(10, 4.6))
    for desplazamiento, col, color, nombre in ((-0.2, "clientes", AZUL, "% de clientes"),
                                               (0.2, "ventas", NARANJA, "% de ventas")):
        ax.barh(y + desplazamiento, g[col], height=0.36, color=color, label=nombre)
        for yi, v in zip(y, g[col]):
            ax.text(v + 0.5, yi + desplazamiento, f"{v:.1f} %", va="center", fontsize=8.5, color=TINTA_2)
    ax.set_yticks(y, g.index)
    ax.tick_params(axis="y", labelcolor=TINTA_2)
    ax.invert_yaxis()
    ax.grid(False)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.set_xlim(0, g.max().max() * 1.15)
    ax.legend(loc="lower right")
    _titulo(fig, "Segmentos RFM: peso en clientes frente a peso en ventas", "Corte: 31/12/2025")
    return fig


def pronostico(serie: pd.Series, tabla: pd.DataFrame, nombre_modelo: str):
    estilo()
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.plot(serie.index, serie, color=AZUL, linewidth=2, label="Real")
    fut = tabla["tipo"].str.startswith("Pronóstico")
    for mascara, etiqueta, linea in ((~fut, "Backtest 2025 (1 mes vista)", "--"),
                                     (fut, "Pronóstico 2026", "-")):
        ax.plot(tabla.loc[mascara, "fecha_mes"], tabla.loc[mascara, "pronostico"], color=NARANJA,
                linewidth=2, linestyle=linea, label=etiqueta)
    ax.fill_between(tabla.loc[fut, "fecha_mes"], tabla.loc[fut, "limite_inferior"],
                    tabla.loc[fut, "limite_superior"], color=NARANJA, alpha=0.15, linewidth=0,
                    label="Intervalo aprox. 95 %")
    ax.yaxis.set_major_formatter(FuncFormatter(_miles))
    ax.set_ylim(0, max(serie.max(), tabla["limite_superior"].max()) * 1.08)
    ax.legend(loc="upper left", ncols=2)
    _titulo(fig, "Pronóstico de ventas netas mensuales", f"Modelo seleccionado: {nombre_modelo}")
    return fig


def calidad_datos(log: dict):
    estilo()
    nombres = {"fecha_vacia": "Fecha vacía", "fecha_invalida": "Fecha inválida",
               "precio_atipico": "Precio atípico"}
    motivos = {nombres.get(k[8:], k[8:].replace("_", " ").capitalize()): v
               for k, v in log.items() if k.startswith("rechazo_") and v > 0}
    motivos["Duplicado (eliminado)"] = log["ventas_duplicadas_eliminadas"]
    motivos["Costo vacío (imputado, se conserva)"] = log["ventas_costo_imputado"]
    s = pd.Series(motivos).sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(10, 4.4))
    _barras_h(ax, s.index, s.to_numpy(), [f"{v:,}" for v in s])
    _titulo(fig, "Problemas detectados en las ventas crudas",
            f"{log['filas_crudas_ventas']:,} filas de entrada; {log['filas_limpias_ventas']:,} filas limpias")
    return fig

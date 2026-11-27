"""Funciones de análisis compartidas por el EDA, los modelos y el notebook."""
from __future__ import annotations

import pandas as pd

import config


def cargar_datos() -> dict[str, pd.DataFrame]:
    """Lee los CSV limpios. `detalle` es la tabla de hechos unida a sus dimensiones."""
    def leer(nombre: str, fechas=()) -> pd.DataFrame:
        ruta = config.DATA_CLEAN / f"{nombre}.csv"
        if not ruta.exists():
            raise FileNotFoundError(f"Falta {ruta}. Ejecuta primero python/run_etl.py")
        return pd.read_csv(ruta, parse_dates=list(fechas), encoding="utf-8")

    ventas = leer("fact_ventas", ["fecha"])
    clientes = leer("dim_cliente", ["fecha_alta"])
    productos = leer("dim_producto")
    tiendas = leer("dim_tienda", ["fecha_apertura"])
    detalle = (ventas
               .merge(productos[["producto_id", "nombre", "categoria", "subcategoria"]], on="producto_id")
               .merge(tiendas[["tienda_id", "nombre", "region", "canal"]].rename(columns={"nombre": "tienda"}),
                      on="tienda_id")
               .merge(clientes[["cliente_id", "segmento"]], on="cliente_id")
               .rename(columns={"nombre": "producto"}))
    detalle["anio"] = detalle["fecha"].dt.year
    detalle["mes"] = detalle["fecha"].dt.month
    return {"ventas": ventas, "clientes": clientes, "productos": productos,
            "tiendas": tiendas, "detalle": detalle}


def resumir(df: pd.DataFrame, por) -> pd.DataFrame:
    """Ventas, margen, % margen, % descuento, pedidos y ticket promedio por grupo."""
    g = df.groupby(por).agg(
        ventas_netas=("venta_neta", "sum"), margen=("margen", "sum"),
        venta_bruta=("venta_bruta", "sum"), descuento=("descuento_monto", "sum"),
        unidades=("cantidad", "sum"), pedidos=("pedido_id", "nunique"),
        clientes=("cliente_id", "nunique"))
    g["margen_pct"] = 100 * g["margen"] / g["ventas_netas"]
    g["descuento_pct"] = 100 * g["descuento"] / g["venta_bruta"]
    g["ticket_promedio"] = g["ventas_netas"] / g["pedidos"]
    return g


def variacion_pct(actual: float, anterior: float) -> float:
    return 100 * (actual / anterior - 1)


def por_descuento(df: pd.DataFrame) -> pd.DataFrame:
    nivel = (df["descuento_pct"] * 100).round().astype(int).rename("nivel_descuento")
    g = df.assign(perdida=(df["margen"] < 0)).groupby(nivel).agg(
        lineas=("venta_id", "size"), ventas_netas=("venta_neta", "sum"),
        margen=("margen", "sum"), pct_lineas_perdida=("perdida", "mean"))
    g["margen_pct"] = 100 * g["margen"] / g["ventas_netas"]
    g["pct_lineas_perdida"] *= 100
    return g


def pareto_clientes(df: pd.DataFrame) -> dict:
    ventas = df.groupby("cliente_id")["venta_neta"].sum().sort_values(ascending=False)
    acumulado = ventas.cumsum() / ventas.sum()
    n80 = int((acumulado < 0.8).sum()) + 1
    return {"clientes_compradores": int(len(ventas)),
            "clientes_para_80pct": n80,
            "pct_clientes_para_80pct": 100 * n80 / len(ventas),
            "pct_ventas_top_20pct_clientes": 100 * float(ventas.iloc[:round(len(ventas) * 0.2)].sum() / ventas.sum())}


def cohortes(df: pd.DataFrame, max_mes: int = 12) -> pd.DataFrame:
    """Matriz de retención (% de la cohorte que compra n meses después de su primera compra)."""
    compras = df[["cliente_id"]].assign(indice=df["fecha"].dt.year * 12 + df["fecha"].dt.month - 1)
    compras = compras.drop_duplicates()
    inicio = compras.groupby("cliente_id")["indice"].min()
    compras["inicio"] = compras["cliente_id"].map(inicio)
    compras["mes_n"] = compras["indice"] - compras["inicio"]
    tabla = compras[compras["mes_n"] <= max_mes].groupby(["inicio", "mes_n"]).size().unstack()
    retencion = 100 * tabla.div(tabla[0], axis=0)
    retencion.index = [f"{i // 12}-{i % 12 + 1:02d}" for i in retencion.index]
    return retencion


def descomponer_margen(df: pd.DataFrame, anterior: int, actual: int) -> pd.DataFrame:
    """Separa el cambio del margen % (en puntos) por categoría en dos efectos:

    * efecto_tasa_pp  : la categoría gana o pierde margen % (precio, costo, descuento)
    * efecto_mezcla_pp: cambia el peso de la categoría en las ventas
    La suma de ambos efectos es el cambio total del margen %.
    """
    a = resumir(df[df["anio"] == anterior], "categoria")
    b = resumir(df[df["anio"] == actual], "categoria")
    peso_a = a["ventas_netas"] / a["ventas_netas"].sum()
    peso_b = b["ventas_netas"] / b["ventas_netas"].sum()
    return pd.DataFrame({
        "margen_pct_anterior": a["margen_pct"], "margen_pct_actual": b["margen_pct"],
        "descuento_pct_anterior": a["descuento_pct"], "descuento_pct_actual": b["descuento_pct"],
        "efecto_tasa_pp": peso_b * (b["margen_pct"] - a["margen_pct"]),
        "efecto_mezcla_pp": (peso_b - peso_a) * a["margen_pct"]})


def calcular_hallazgos(datos: dict[str, pd.DataFrame]) -> dict:
    """Todas las cifras que se citan en el README y el notebook."""
    d = datos["detalle"]
    anual = resumir(d, "anio")
    categoria = resumir(d[d["anio"] == 2025], "categoria")
    categoria_total = resumir(d, "categoria")
    canal = resumir(d, ["anio", "canal"])
    region = d.pivot_table(index="region", columns="anio", values="venta_neta", aggfunc="sum")
    descuento = por_descuento(d)
    mensual = d.groupby(["anio", "mes"])["venta_neta"].sum()
    q4 = d[d["mes"] >= 11].groupby("anio")["venta_neta"].sum() / d.groupby("anio")["venta_neta"].sum()
    productos = d.groupby("producto")["venta_neta"].sum().sort_values(ascending=False)
    margen_prod = d.groupby("producto")[["venta_neta", "margen"]].sum().loc[productos.index[0]]

    # Crecimiento comparable: excluye la tienda abierta en 2024
    comparables = datos["tiendas"].loc[datos["tiendas"]["fecha_apertura"] < "2023-01-01", "tienda_id"]
    comp = d[d["tienda_id"].isin(comparables)].groupby("anio")["venta_neta"].sum()

    h = {
        "total": {"ventas_netas": float(d["venta_neta"].sum()), "margen": float(d["margen"].sum()),
                  "margen_pct": 100 * float(d["margen"].sum() / d["venta_neta"].sum()),
                  "pedidos": int(d["pedido_id"].nunique()), "lineas": int(len(d)),
                  "clientes": int(d["cliente_id"].nunique()),
                  "descuento_monto": float(d["descuento_monto"].sum())},
        "anual": {str(a): {k: float(v) for k, v in f.items()} for a, f in anual.iterrows()},
        "crecimiento": {
            "ventas_2024": variacion_pct(anual.loc[2024, "ventas_netas"], anual.loc[2023, "ventas_netas"]),
            "ventas_2025": variacion_pct(anual.loc[2025, "ventas_netas"], anual.loc[2024, "ventas_netas"]),
            "margen_2024": variacion_pct(anual.loc[2024, "margen"], anual.loc[2023, "margen"]),
            "margen_2025": variacion_pct(anual.loc[2025, "margen"], anual.loc[2024, "margen"]),
            "pedidos_2025": variacion_pct(anual.loc[2025, "pedidos"], anual.loc[2024, "pedidos"]),
            "ticket_2025": variacion_pct(anual.loc[2025, "ticket_promedio"], anual.loc[2024, "ticket_promedio"]),
            "comparable_2025": variacion_pct(comp[2025], comp[2024]),
        },
        "categoria_2025": {c: {"ventas_netas": float(f["ventas_netas"]),
                               "participacion_pct": 100 * float(f["ventas_netas"] / categoria["ventas_netas"].sum()),
                               "participacion_margen_pct": 100 * float(f["margen"] / categoria["margen"].sum()),
                               "margen_pct": float(f["margen_pct"])} for c, f in categoria.iterrows()},
        "categoria_total": {c: {"ventas_netas": float(f["ventas_netas"]), "margen_pct": float(f["margen_pct"])}
                            for c, f in categoria_total.iterrows()},
        "margen_tecnologia_por_anio": {str(a): float(v) for a, v in
                                       resumir(d[d["categoria"] == "Tecnología"], "anio")["margen_pct"].items()},
        "canal": {f"{a}|{c}": {"ventas_netas": float(f["ventas_netas"]),
                               "participacion_pct": 100 * float(f["ventas_netas"] / anual.loc[a, "ventas_netas"]),
                               "margen_pct": float(f["margen_pct"]),
                               "descuento_pct": float(f["descuento_pct"])} for (a, c), f in canal.iterrows()},
        "region": {r: {"ventas_2025": float(f[2025]),
                       "crec_2025": variacion_pct(f[2025], f[2024])} for r, f in region.iterrows()},
        "descuento": {str(n): {k: float(v) for k, v in f.items()} for n, f in descuento.iterrows()},
        "estacionalidad": {
            "pct_ventas_nov_dic": {str(a): 100 * float(v) for a, v in q4.items()},
            "mejor_mes": "%d-%02d" % mensual.idxmax(), "mejor_mes_ventas": float(mensual.max()),
            "peor_mes": "%d-%02d" % mensual.idxmin(), "peor_mes_ventas": float(mensual.min()),
        },
        "top_producto": {"nombre": productos.index[0], "ventas_netas": float(productos.iloc[0]),
                         "margen_pct": 100 * float(margen_prod["margen"] / margen_prod["venta_neta"])},
        "pct_ventas_top10_productos": 100 * float(productos.head(10).sum() / productos.sum()),
        "pareto": pareto_clientes(d),
    }
    puente = descomponer_margen(d, 2024, 2025)
    h["margen_2025_vs_2024"] = {
        "cambio_total_pp": float(anual.loc[2025, "margen_pct"] - anual.loc[2024, "margen_pct"]),
        "efecto_tasa_pp": float(puente["efecto_tasa_pp"].sum()),
        "efecto_mezcla_pp": float(puente["efecto_mezcla_pp"].sum()),
        "efecto_tasa_tecnologia_pp": float(puente.loc["Tecnología", "efecto_tasa_pp"]),
        "descuento_tecnologia_2024": float(puente.loc["Tecnología", "descuento_pct_anterior"]),
        "descuento_tecnologia_2025": float(puente.loc["Tecnología", "descuento_pct_actual"]),
    }
    oriente = d[d["region"] == "Oriente"].pivot_table(index="tienda_id", columns="anio",
                                                      values="venta_neta", aggfunc="sum").fillna(0)
    h["oriente_por_tienda"] = {t: {str(a): float(v) for a, v in f.items()} for t, f in oriente.iterrows()}

    retencion = cohortes(d)
    # Retención media de las cohortes 2024 (clientes nuevos reales, con 12 meses de seguimiento)
    cohortes_2024 = retencion[retencion.index.str.startswith("2024")]
    h["cohortes_2024"] = {f"mes_{n}": float(cohortes_2024[n].mean()) for n in (1, 3, 6, 12)}
    return h

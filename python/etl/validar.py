"""Validaciones de calidad sobre los datos ya limpios.

Si alguna falla, el pipeline se detiene ANTES de cargar la base de datos.
"""
from __future__ import annotations

import pandas as pd


class ErrorCalidad(Exception):
    """Se lanza cuando al menos una validación obligatoria no se cumple."""


def validar(tablas: dict[str, pd.DataFrame]) -> list[dict]:
    fecha, cli = tablas["dim_fecha"], tablas["dim_cliente"]
    pro, tie, ven = tablas["dim_producto"], tablas["dim_tienda"], tablas["fact_ventas"]
    resultados: list[dict] = []

    def comprobar(nombre: str, filas_malas: int) -> None:
        filas = int(filas_malas)
        resultados.append({"validacion": nombre, "filas_con_error": filas, "ok": filas == 0})

    # Unicidad de claves
    for nombre, tabla, col in (("dim_fecha", fecha, "fecha"), ("dim_cliente", cli, "cliente_id"),
                               ("dim_producto", pro, "producto_id"), ("dim_tienda", tie, "tienda_id"),
                               ("fact_ventas", ven, "venta_id")):
        comprobar(f"clave_unica_{nombre}", tabla[col].duplicated().sum())

    # Integridad referencial
    for col, dim in (("fecha", fecha), ("cliente_id", cli), ("producto_id", pro), ("tienda_id", tie)):
        comprobar(f"integridad_fact_ventas_{col}", (~ven[col].isin(dim[col])).sum())

    # Completitud (email es el único campo opcional)
    comprobar("sin_nulos_fact_ventas", ven.isna().any(axis=1).sum())
    comprobar("sin_nulos_dim_cliente", cli.drop(columns="email").isna().any(axis=1).sum())
    comprobar("sin_nulos_dim_producto", pro.isna().any(axis=1).sum())
    comprobar("sin_nulos_dim_tienda", tie.drop(columns="metros_cuadrados").isna().any(axis=1).sum())

    # Rangos
    comprobar("cantidad_positiva", (ven["cantidad"] <= 0).sum())
    comprobar("precio_positivo", (ven["precio_unitario"] <= 0).sum())
    comprobar("costo_positivo", (ven["costo_unitario"] <= 0).sum())
    comprobar("descuento_entre_0_y_90pct", (~ven["descuento_pct"].between(0, 0.9)).sum())
    comprobar("costo_lista_menor_que_precio_lista", (pro["costo_estandar"] >= pro["precio_lista"]).sum())

    # Consistencia aritmética (tolerancia de 1 centavo)
    comprobar("venta_neta_cuadra",
              ((ven["venta_bruta"] - ven["descuento_monto"] - ven["venta_neta"]).abs() > 0.01).sum())
    comprobar("margen_cuadra", ((ven["venta_neta"] - ven["costo_total"] - ven["margen"]).abs() > 0.01).sum())

    # Coherencia temporal
    alta = ven["cliente_id"].map(cli.set_index("cliente_id")["fecha_alta"])
    comprobar("venta_posterior_al_alta_del_cliente", (ven["fecha"] < alta).sum())
    apertura = ven["tienda_id"].map(tie.set_index("tienda_id")["fecha_apertura"])
    comprobar("venta_posterior_a_apertura_de_tienda", (ven["fecha"] < apertura).sum())

    # Un pedido pertenece a un único cliente, tienda y fecha
    distintos = ven.groupby("pedido_id")[["fecha", "cliente_id", "tienda_id"]].nunique()
    comprobar("pedido_consistente", (distintos > 1).any(axis=1).sum())

    # Calendario continuo (requisito de las funciones de inteligencia de tiempo en DAX)
    dias_esperados = (fecha["fecha"].max() - fecha["fecha"].min()).days + 1
    comprobar("calendario_sin_huecos", abs(dias_esperados - len(fecha)))
    return resultados


def exigir(resultados: list[dict]) -> None:
    fallidas = [r for r in resultados if not r["ok"]]
    if fallidas:
        detalle = ", ".join(f"{r['validacion']} ({r['filas_con_error']})" for r in fallidas)
        raise ErrorCalidad(f"Validaciones fallidas: {detalle}")

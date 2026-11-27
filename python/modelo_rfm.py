"""Segmentación de clientes RFM con validación temporal.

RFM = Recencia (cuándo compró por última vez), Frecuencia (cuántos pedidos)
y Monetario (cuánto gastó). Cada dimensión se puntúa de 1 a 5 por quintiles.

Validación: se segmenta con datos HASTA el 30/06/2025 y se mide qué porcentaje de
cada segmento vuelve a comprar entre julio y diciembre de 2025.

Uso:  python python/modelo_rfm.py
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import config
from analisis import cargar_datos

CORTE_VALIDACION = pd.Timestamp("2025-06-30")
ORDEN_SEGMENTOS = ["Campeones", "Leales", "Recientes", "Necesitan atención", "En riesgo", "Hibernando"]


def ntile(df: pd.DataFrame, orden: list[str], grupos: int = 5) -> pd.Series:
    """Equivalente a la función de ventana SQL NTILE(grupos) OVER (ORDER BY orden)."""
    indices = df.sort_values(orden, kind="mergesort").index
    base, resto = divmod(len(df), grupos)
    tamanos = [base + (1 if i < resto else 0) for i in range(grupos)]
    return pd.Series(np.repeat(np.arange(1, grupos + 1), tamanos), index=indices).reindex(df.index)


def asignar_segmento(r: int, f: int) -> str:
    if r >= 4 and f >= 4:
        return "Campeones"
    if r >= 3 and f >= 3:
        return "Leales"
    if r >= 4:
        return "Recientes"
    if r == 3:
        return "Necesitan atención"
    if f >= 3:
        return "En riesgo"
    return "Hibernando"


def calcular_rfm(ventas: pd.DataFrame, fecha_corte: pd.Timestamp) -> pd.DataFrame:
    """RFM usando únicamente ventas con fecha <= fecha_corte (sin fuga de información)."""
    historico = ventas[ventas["fecha"] <= fecha_corte]
    rfm = historico.groupby("cliente_id").agg(
        primera_compra=("fecha", "min"), ultima_compra=("fecha", "max"), frecuencia=("pedido_id", "nunique"),
        monetario=("venta_neta", "sum")).reset_index()
    rfm["monetario"] = rfm["monetario"].round(2)
    rfm["recencia_dias"] = (fecha_corte - rfm["ultima_compra"]).dt.days
    # Los empates se rompen con el monto (y el id) para que Python y SQL coincidan
    rfm["puntaje_r"] = ntile(rfm, ["ultima_compra", "monetario", "cliente_id"])
    rfm["puntaje_f"] = ntile(rfm, ["frecuencia", "monetario", "cliente_id"])
    rfm["puntaje_m"] = ntile(rfm, ["monetario", "cliente_id"])
    rfm["segmento_rfm"] = [asignar_segmento(r, f) for r, f in zip(rfm["puntaje_r"], rfm["puntaje_f"])]
    return rfm


def auc(puntaje: pd.Series, objetivo: pd.Series) -> float:
    """Área bajo la curva ROC mediante el estadístico de Mann-Whitney (admite empates)."""
    rangos = puntaje.rank(method="average")
    positivos = int(objetivo.sum())
    negativos = len(objetivo) - positivos
    return float((rangos[objetivo == 1].sum() - positivos * (positivos + 1) / 2) / (positivos * negativos))


def validar_rfm(ventas: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    rfm = calcular_rfm(ventas, CORTE_VALIDACION)
    futuro = ventas[ventas["fecha"] > CORTE_VALIDACION].groupby("cliente_id")["venta_neta"].sum()
    rfm["recompro"] = rfm["cliente_id"].isin(futuro.index).astype(int)
    rfm["venta_futura"] = rfm["cliente_id"].map(futuro).fillna(0)
    tasa_base = rfm["recompro"].mean()

    tabla = rfm.groupby("segmento_rfm").agg(
        clientes=("cliente_id", "size"), tasa_recompra=("recompro", "mean"),
        venta_futura_media=("venta_futura", "mean"),
        venta_futura_total=("venta_futura", "sum")).reindex(ORDEN_SEGMENTOS).reset_index()
    tabla["lift"] = tabla["tasa_recompra"] / tasa_base
    tabla["pct_venta_futura"] = tabla["venta_futura_total"] / tabla["venta_futura_total"].sum()

    puntaje_total = rfm["puntaje_r"] + rfm["puntaje_f"] + rfm["puntaje_m"]
    # El 20 % con mejor puntaje: qué proporción de la venta futura concentra
    top20 = puntaje_total.rank(method="first", ascending=False) <= round(len(rfm) * 0.2)
    metricas = {
        "fecha_corte_validacion": str(CORTE_VALIDACION.date()),
        "ventana_futura": "2025-07-01 a 2025-12-31",
        "clientes_evaluados": int(len(rfm)),
        "tasa_recompra_base": round(float(tasa_base), 4),
        "auc_puntaje_rfm": round(auc(puntaje_total, rfm["recompro"]), 4),
        "auc_solo_recencia": round(auc(-rfm["recencia_dias"], rfm["recompro"]), 4),
        "auc_solo_frecuencia": round(auc(rfm["frecuencia"], rfm["recompro"]), 4),
        "pct_venta_futura_top20_rfm": round(float(rfm.loc[top20, "venta_futura"].sum()
                                                  / rfm["venta_futura"].sum()), 4),
    }
    return tabla, metricas


def main() -> None:
    config.preparar_consola()
    ventas = cargar_datos()["ventas"]

    # 1) Segmentación vigente (al último día con datos) para el dashboard
    vigente = calcular_rfm(ventas, ventas["fecha"].max())
    columnas = ["cliente_id", "primera_compra", "ultima_compra", "recencia_dias", "frecuencia", "monetario",
                "puntaje_r", "puntaje_f", "puntaje_m", "segmento_rfm"]
    vigente[columnas].sort_values("cliente_id").to_csv(
        config.DATA_CLEAN / "cliente_rfm.csv", index=False, encoding="utf-8",
        lineterminator="\n", date_format="%Y-%m-%d")

    # 2) Validación fuera de muestra
    tabla, metricas = validar_rfm(ventas)
    config.DOCS_RESULTADOS.mkdir(parents=True, exist_ok=True)
    tabla.round(4).to_csv(config.DOCS_RESULTADOS / "rfm_validacion.csv", index=False,
                          encoding="utf-8", lineterminator="\n")
    (config.DOCS_RESULTADOS / "rfm_metricas.json").write_text(
        json.dumps(metricas, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
    print(tabla.round(3).to_string(index=False))
    print(json.dumps(metricas, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

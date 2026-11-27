"""Análisis exploratorio: genera los gráficos de docs/img y el resumen de cifras clave.

Uso:  python python/eda.py   (después de run_etl.py y de los dos modelos)
"""
from __future__ import annotations

import json

import matplotlib

matplotlib.use("Agg")  # no necesita ventana gráfica

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

import config  # noqa: E402
import graficos  # noqa: E402
from analisis import calcular_hallazgos, cargar_datos, resumir  # noqa: E402
from modelo_pronostico import serie_mensual  # noqa: E402


def _redondear(objeto, decimales: int = 2):
    if isinstance(objeto, dict):
        return {k: _redondear(v, decimales) for k, v in objeto.items()}
    return round(objeto, decimales) if isinstance(objeto, float) else objeto


def main() -> None:
    config.preparar_consola()
    datos = cargar_datos()
    d = datos["detalle"]

    print("Dimensiones:", {k: v.shape for k, v in datos.items()})
    print("\nResumen numérico de las ventas:")
    print(datos["ventas"][["cantidad", "precio_unitario", "descuento_pct", "venta_neta", "margen"]]
          .describe().round(2).to_string())
    print("\nResultados anuales:")
    print(resumir(d, "anio")[["ventas_netas", "margen", "margen_pct", "pedidos", "ticket_promedio"]]
          .round(2).to_string())

    rfm = pd.read_csv(config.DATA_CLEAN / "cliente_rfm.csv", encoding="utf-8")
    pron = pd.read_csv(config.DATA_CLEAN / "pronostico_ventas.csv", parse_dates=["fecha_mes"], encoding="utf-8")
    calidad = json.loads((config.DATA_QUALITY / "reporte_calidad.json").read_text(encoding="utf-8"))

    figuras = {
        "01_ventas_mensuales": graficos.ventas_mensuales(d),
        "02_kpis_anuales": graficos.kpis_anuales(d),
        "03_categorias": graficos.categorias(d),
        "04_margen_por_descuento": graficos.margen_por_descuento(d),
        "05_mix_canal": graficos.mix_canal(d),
        "06_top_productos": graficos.top_productos(d),
        "07_pareto_clientes": graficos.pareto(d),
        "08_cohortes": graficos.mapa_cohortes(d),
        "09_segmentos_rfm": graficos.segmentos_rfm(rfm),
        "10_pronostico": graficos.pronostico(serie_mensual(datos["ventas"]), pron, pron["modelo"].iloc[0]),
        "11_calidad_datos": graficos.calidad_datos(calidad["limpieza"]),
    }
    config.DOCS_IMG.mkdir(parents=True, exist_ok=True)
    for nombre, figura in figuras.items():
        figura.savefig(config.DOCS_IMG / f"{nombre}.png", dpi=130)
        plt.close(figura)
    print(f"\n{len(figuras)} gráficos guardados en docs/img/")

    config.DOCS_RESULTADOS.mkdir(parents=True, exist_ok=True)
    (config.DOCS_RESULTADOS / "hallazgos.json").write_text(
        json.dumps(_redondear(calcular_hallazgos(datos)), ensure_ascii=False, indent=2),
        encoding="utf-8", newline="\n")
    print("Cifras clave en docs/resultados/hallazgos.json")


if __name__ == "__main__":
    main()

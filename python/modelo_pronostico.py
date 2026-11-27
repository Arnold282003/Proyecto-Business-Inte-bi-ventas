"""Pronóstico de ventas netas mensuales.

Se comparan tres modelos sencillos y explicables:
  1. ingenuo_estacional : mismo mes del año anterior (línea base obligatoria).
  2. estacional_tendencia: mismo mes del año anterior x crecimiento interanual
                           de los últimos 3 meses.
  3. regresion_log      : log(ventas) = tendencia lineal + efecto de cada mes.

Evaluación con origen móvil (12 pronósticos a un mes vista durante 2025): para
pronosticar cada mes solo se usan los meses anteriores. Además se prueba un
horizonte de 6 meses (entrenando hasta junio de 2025).

Uso:  python python/modelo_pronostico.py
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import config
from analisis import cargar_datos

HORIZONTE_FUTURO = 6


def serie_mensual(ventas: pd.DataFrame) -> pd.Series:
    return ventas.set_index("fecha")["venta_neta"].resample("MS").sum()


def _disenar(posiciones: np.ndarray, meses: np.ndarray) -> np.ndarray:
    """Matriz de diseño: intercepto, tendencia y 11 variables indicadoras de mes."""
    columnas = [np.ones(len(posiciones)), posiciones]
    columnas += [(meses == m).astype(float) for m in range(2, 13)]
    return np.column_stack(columnas)


def regresion_log(historia: pd.Series, horizonte: int) -> np.ndarray:
    n = len(historia)
    x = _disenar(np.arange(n), historia.index.month.to_numpy())
    coef, *_ = np.linalg.lstsq(x, np.log(historia.to_numpy()), rcond=None)
    futuras = pd.date_range(historia.index[-1], periods=horizonte + 1, freq="MS")[1:]
    return np.exp(_disenar(np.arange(n, n + horizonte), futuras.month.to_numpy()) @ coef)


def ingenuo_estacional(historia: pd.Series, horizonte: int) -> np.ndarray:
    return np.array([historia.iloc[-12 + (h % 12)] for h in range(horizonte)])


def estacional_tendencia(historia: pd.Series, horizonte: int) -> np.ndarray:
    crecimiento = historia.iloc[-3:].sum() / historia.iloc[-15:-12].sum()
    return ingenuo_estacional(historia, horizonte) * crecimiento


MODELOS = {"ingenuo_estacional": ingenuo_estacional,
           "estacional_tendencia": estacional_tendencia,
           "regresion_log": regresion_log}


def metricas(real: np.ndarray, pronostico: np.ndarray) -> dict:
    error = pronostico - real
    return {"mae": round(float(np.mean(np.abs(error))), 2),
            "rmse": round(float(np.sqrt(np.mean(error ** 2))), 2),
            "mape_pct": round(float(np.mean(np.abs(error) / real) * 100), 2),
            "sesgo_pct": round(float(error.sum() / real.sum() * 100), 2)}


def origen_movil(serie: pd.Series, modelo, inicio: str = "2025-01-01") -> np.ndarray:
    """Pronóstico a un paso para cada mes desde `inicio`, usando solo el pasado."""
    return np.array([modelo(serie[serie.index < mes], 1)[0] for mes in serie[inicio:].index])


def evaluar(serie: pd.Series):
    real = serie["2025-01-01":]
    predicciones = {n: origen_movil(serie, m) for n, m in MODELOS.items()}
    un_paso = {n: metricas(real.to_numpy(), p) for n, p in predicciones.items()}
    entrenamiento, prueba = serie[:"2025-06-01"], serie["2025-07-01":]
    seis_meses = {n: metricas(prueba.to_numpy(), m(entrenamiento, len(prueba))) for n, m in MODELOS.items()}
    return real, predicciones, un_paso, seis_meses


def main() -> None:
    config.preparar_consola()
    serie = serie_mensual(cargar_datos()["ventas"])
    real, predicciones, un_paso, seis_meses = evaluar(serie)

    mejor = min(un_paso, key=lambda n: un_paso[n]["mape_pct"])
    futuro = MODELOS[mejor](serie, HORIZONTE_FUTURO)
    meses_futuros = pd.date_range(serie.index[-1], periods=HORIZONTE_FUTURO + 1, freq="MS")[1:]

    # Intervalo aproximado al 95 % a partir de la dispersión de los errores logarítmicos
    sigma = float(np.std(np.log(real.to_numpy() / predicciones[mejor]), ddof=1))
    factor = np.exp(1.96 * sigma)

    filas = []
    for fecha, y, p in zip(real.index, real.to_numpy(), predicciones[mejor]):
        filas.append((fecha, "Backtest 2025", round(y, 2), round(p, 2), round(p / factor, 2), round(p * factor, 2)))
    for fecha, p in zip(meses_futuros, futuro):
        filas.append((fecha, "Pronóstico 2026", None, round(p, 2), round(p / factor, 2), round(p * factor, 2)))
    tabla = pd.DataFrame(filas, columns=["fecha_mes", "tipo", "ventas_reales", "pronostico",
                                         "limite_inferior", "limite_superior"])
    tabla["modelo"] = mejor
    tabla.to_csv(config.DATA_CLEAN / "pronostico_ventas.csv", index=False, encoding="utf-8",
                 lineterminator="\n", date_format="%Y-%m-%d")

    resumen = {"mejor_modelo": mejor, "un_paso_2025": un_paso, "seis_meses_jul_dic_2025": seis_meses,
               "pronostico_ene_jun_2026": round(float(futuro.sum()), 2),
               "real_ene_jun_2025": round(float(serie["2025-01-01":"2025-06-01"].sum()), 2),
               # Escenarios: cuánto cambia la proyección según el modelo elegido
               "escenarios_ene_jun_2026": {n: round(float(m(serie, HORIZONTE_FUTURO).sum()), 2)
                                           for n, m in MODELOS.items()},
               "nota": ("El mejor modelo se eligió con el mismo backtest que se reporta, por lo que su "
                        "error es algo optimista. Los datos son sintéticos, con patrones más regulares "
                        "que los reales.")}
    config.DOCS_RESULTADOS.mkdir(parents=True, exist_ok=True)
    (config.DOCS_RESULTADOS / "pronostico_metricas.json").write_text(
        json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
    print(json.dumps(resumen, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

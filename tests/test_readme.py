"""Comprueba que las cifras citadas en README.md coinciden con los resultados generados.

Cada texto esperado se construye a partir de los datos; si los datos cambian,
la prueba falla hasta que el README se actualice.
"""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))

import pandas as pd  # noqa: E402

from analisis import calcular_hallazgos, cargar_datos  # noqa: E402


def _json(ruta: str) -> dict:
    return json.loads((ROOT / ruta).read_text(encoding="utf-8"))


class TestCifrasDelReadme(unittest.TestCase):
    def test_cifras(self):
        readme = " ".join((ROOT / "README.md").read_text(encoding="utf-8").split())
        h = calcular_hallazgos(cargar_datos())
        calidad = _json("data/quality/reporte_calidad.json")["limpieza"]
        rfm_m = _json("docs/resultados/rfm_metricas.json")
        pron = _json("docs/resultados/pronostico_metricas.json")
        rfm = pd.read_csv(ROOT / "data/clean/cliente_rfm.csv")
        campeones = rfm[rfm["segmento_rfm"] == "Campeones"]
        g, m, p = h["crecimiento"], h["margen_2025_vs_2024"], h["pareto"]
        tec, hogar = h["categoria_2025"]["Tecnología"], h["categoria_2025"]["Hogar y Decoración"]
        online, fisica = h["canal"]["2025|Online"], h["canal"]["2025|Tienda física"]

        esperados = [
            f"| {a} | ${v['ventas_netas']:,.0f} | ${v['margen']:,.0f} | {v['margen_pct']:.1f} % "
            f"| {v['pedidos']:,.0f} | ${v['ticket_promedio']:.2f} |" for a, v in h["anual"].items()]
        esperados += [
            f"subieron {g['ventas_2024']:.1f} % en 2024 y {g['ventas_2025']:.1f} % en 2025",
            f"{g['margen_2024']:.1f} % y solo {g['margen_2025']:.1f} %",
            f"las ventas de 2025 crecieron {g['comparable_2025']:.1f} %",
            f"De −{-m['cambio_total_pp']:.2f} puntos, −{-m['efecto_tasa_pp']:.2f} son",
            f"(−{-m['efecto_tasa_tecnologia_pp']:.2f} de Tecnología) y −{-m['efecto_mezcla_pp']:.2f} efecto mezcla",
            f"se mantuvo en {m['descuento_tecnologia_2025']:.1f} %",
            f"el {tec['participacion_pct']:.1f} % de las ventas y el {tec['participacion_margen_pct']:.1f} % del margen",
            f"(margen {tec['margen_pct']:.1f} %)",
            f"el {hogar['participacion_pct']:.1f} % de las ventas y el {hogar['participacion_margen_pct']:.1f} % "
            f"del margen ({hogar['margen_pct']:.1f} %)",
            f"*{h['top_producto']['nombre']}*, deja {h['top_producto']['margen_pct']:.1f} % de margen",
            f"{h['descuento']['0']['margen_pct']:.1f} % sin descuento, {h['descuento']['20']['margen_pct']:.1f} % con "
            f"20 % y {h['descuento']['30']['margen_pct']:.1f} % con 30 %",
            f"({h['descuento']['30']['pct_lineas_perdida']:.1f} % de esas líneas",
            f"del {h['canal']['2023|Online']['participacion_pct']:.1f} % al {online['participacion_pct']:.1f} %",
            f"({online['descuento_pct']:.1f} % frente a {fisica['descuento_pct']:.1f} %)",
            f"({online['margen_pct']:.1f} % frente a {fisica['margen_pct']:.1f} %)",
            ", ".join(f"{r} +{h['region'][r]['crec_2025']:.1f} %" for r in ("Centro", "Norte", "Oriente", "Sur")),
            f"de {h['oriente_por_tienda']['T12']['2023'] / 1000:.0f} mil (2023) a "
            f"{h['oriente_por_tienda']['T12']['2025'] / 1000:.0f} mil (2025)",
            f"el {p['pct_clientes_para_80pct']:.1f} % de los clientes genera el 80 %",
            f"el {h['cohortes_2024']['mes_1']:.1f} % vuelve a comprar al mes siguiente y el "
            f"{h['cohortes_2024']['mes_12']:.1f} % compra en el mes 12",
            f"hay {len(campeones)} *Campeones* ({100 * len(campeones) / len(rfm):.1f} % de los compradores)",
            f"suman el {100 * campeones['monetario'].sum() / rfm['monetario'].sum():.1f} % de las ventas",
            f"| Tasa de recompra general | {100 * rfm_m['tasa_recompra_base']:.1f} % |",
            f"| Venta futura concentrada en el 20 % con mejor puntaje | {100 * rfm_m['pct_venta_futura_top20_rfm']:.1f} % |",
            f"| AUC del puntaje RFM sumado | {rfm_m['auc_puntaje_rfm']:.3f} |",
            f"| AUC usando solo la recencia | **{rfm_m['auc_solo_recencia']:.3f}** |",
            f"De **{calidad['filas_crudas_ventas']:,}** filas",
            f"obtienen **{calidad['filas_limpias_ventas']:,}** limpias",
            f"se eliminan {calidad['ventas_duplicadas_eliminadas']} duplicados",
            f"se imputan {calidad['ventas_costo_imputado']} costos",
        ]
        for modelo in ("ingenuo_estacional", "estacional_tendencia", "regresion_log"):
            esperados.append(f"{pron['un_paso_2025'][modelo]['mape_pct']:.2f} %")
            esperados.append(f"{pron['seis_meses_jul_dic_2025'][modelo]['mape_pct']:.2f} %")
        base = pron["real_ene_jun_2025"]
        for modelo in ("regresion_log", "estacional_tendencia"):
            total = pron["escenarios_ene_jun_2026"][modelo]
            esperados.append(f"**${total / 1e6:.2f} M (+{100 * (total / base - 1):.1f} %)**")

        validacion = pd.read_csv(ROOT / "docs/resultados/rfm_validacion.csv").set_index("segmento_rfm")
        c = validacion.loc["Campeones"]
        esperados.append(f"(lift {c['lift']:.2f}) | {100 * c['tasa_recompra']:.1f} % |")

        faltan = [t for t in esperados if t not in readme]
        self.assertEqual(faltan, [], f"{len(faltan)} cifras del README no coinciden con los datos")

        rechazadas = sum(v for k, v in calidad.items() if k.startswith("rechazo_"))
        self.assertIn(f"se envían {rechazadas} filas", readme)
        pct_nov_dic = h["estacionalidad"]["pct_ventas_nov_dic"].values()
        self.assertTrue(all(22.5 <= v <= 23.5 for v in pct_nov_dic))


if __name__ == "__main__":
    unittest.main()

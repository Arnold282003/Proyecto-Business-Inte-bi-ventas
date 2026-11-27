"""Pruebas del proyecto (unittest, biblioteca estándar).

Requiere haber ejecutado antes el pipeline:  python python/run_all.py
Uso:  python -m unittest discover -s tests -v

La prueba de PostgreSQL solo se ejecuta si defines la variable de entorno
NOVAMARKET_PG_DSN (ojo: recrea los esquemas stg y dw de esa base).
"""
from __future__ import annotations

import datetime as dt
import decimal
import os
import sqlite3
import sys
import unittest
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "sql" / "sqlite"))

import pandas as pd  # noqa: E402

import config  # noqa: E402
from analisis import cargar_datos, cohortes, pareto_clientes, resumir  # noqa: E402
from etl.cargar import cargar_postgres  # noqa: E402
from etl.extraer import extraer  # noqa: E402
from etl.limpiar import a_descuento, a_fecha, a_importe, limpiar  # noqa: E402
from etl.validar import ErrorCalidad, exigir, validar  # noqa: E402
from generar_datos import generar_verdad  # noqa: E402
from run_sqlite import ejecutar, leer_consultas  # noqa: E402


class TestFuncionesDeLimpieza(unittest.TestCase):
    def test_fechas_en_tres_formatos(self):
        r = a_fecha(pd.Series(["2024-03-05", "05/03/2024", "2024/03/05", "31/02/2025", "sin fecha", ""]))
        self.assertEqual(list(r[:3]), [pd.Timestamp("2024-03-05")] * 3)
        self.assertTrue(r[3:].isna().all())

    def test_importes(self):
        r = a_importe(pd.Series(["1234.50", "$1,234.50", "1234,50", " $12.00 ", "abc"]))
        self.assertEqual(list(r[:4]), [1234.5, 1234.5, 1234.5, 12.0])
        self.assertTrue(pd.isna(r[4]))

    def test_descuentos(self):
        r = a_descuento(pd.Series(["0.15", "15%", "15", "", "0.00", "5%"]))
        self.assertEqual(list(r), [0.15, 0.15, 0.15, 0.0, 0.0, 0.05])


class TestEtlContraDatosVerdaderos(unittest.TestCase):
    """El ETL, partiendo de los datos sucios, debe recuperar los datos originales."""

    @classmethod
    def setUpClass(cls):
        cls.verdad = generar_verdad()
        cls.tablas, cls.rechazadas, cls.log = limpiar(extraer(config.DATA_RAW), config.FECHA_INICIO,
                                                      config.FECHA_FIN)

    def test_ventas_identicas(self):
        columnas = ["venta_id", "pedido_id", "fecha", "cliente_id", "producto_id", "tienda_id",
                    "cantidad", "precio_unitario", "descuento_pct", "costo_unitario"]
        esperado = self.verdad["ventas"][columnas].reset_index(drop=True)
        obtenido = self.tablas["fact_ventas"][columnas].reset_index(drop=True)
        pd.testing.assert_frame_equal(obtenido, esperado, check_dtype=False)

    def test_dimensiones_identicas(self):
        casos = {
            "dim_cliente": ("clientes", ["cliente_id", "nombre", "segmento", "ciudad", "region",
                                         "fecha_alta", "canal_captacion"]),
            "dim_producto": ("productos", ["producto_id", "nombre", "categoria", "subcategoria",
                                           "marca", "precio_lista", "costo_estandar"]),
            "dim_tienda": ("tiendas", ["tienda_id", "nombre", "ciudad", "region", "canal", "fecha_apertura"]),
        }
        for tabla, (origen, columnas) in casos.items():
            esperado = self.verdad[origen][columnas].reset_index(drop=True)
            obtenido = self.tablas[tabla][columnas].reset_index(drop=True)
            if tabla == "dim_cliente":
                # el canal vacío no se puede recuperar: se marca como 'Desconocido'
                desconocido = obtenido["canal_captacion"] == "Desconocido"
                esperado.loc[desconocido, "canal_captacion"] = "Desconocido"
            pd.testing.assert_frame_equal(obtenido, esperado, check_dtype=False, obj=tabla)

    def test_cuarentena_y_validaciones(self):
        self.assertEqual(len(self.rechazadas), 590)
        exigir(validar(self.tablas))

    def test_las_validaciones_detectan_errores(self):
        malas = OrderedDict((k, v.copy()) for k, v in self.tablas.items())
        malas["fact_ventas"].loc[0, "cliente_id"] = "NO-EXISTE"
        with self.assertRaises(ErrorCalidad):
            exigir(validar(malas))

    def test_csv_limpios_actualizados(self):
        en_disco = pd.read_csv(config.DATA_CLEAN / "fact_ventas.csv")
        self.assertEqual(len(en_disco), len(self.tablas["fact_ventas"]))
        self.assertAlmostEqual(en_disco["venta_neta"].sum(),
                               self.tablas["fact_ventas"]["venta_neta"].sum(), places=2)


def resultados_sqlite() -> dict:
    consultas = leer_consultas(ROOT / "sql" / "sqlite" / "05_consultas.sql")
    con = sqlite3.connect(config.SQLITE_DB)
    try:
        return {nombre: ejecutar(con, sql) for nombre, sql in consultas.items()}
    finally:
        con.close()


def como_tabla(resultado) -> pd.DataFrame:
    columnas, filas = resultado
    return pd.DataFrame(filas, columns=columnas)


class TestSqlCoincideConPython(unittest.TestCase):
    """Dos implementaciones independientes (SQL y pandas) deben dar las mismas cifras."""

    @classmethod
    def setUpClass(cls):
        cls.sql = {n: como_tabla(r) for n, r in resultados_sqlite().items()}
        cls.datos = cargar_datos()
        cls.d = cls.datos["detalle"]

    def test_trece_consultas_con_resultados(self):
        self.assertEqual(len(self.sql), 13)
        for nombre, tabla in self.sql.items():
            self.assertGreater(len(tabla), 0, nombre)

    def test_kpis_anuales(self):
        sql = self.sql["q01_kpis_anuales"].set_index("anio")
        py = resumir(self.d, "anio")
        for col in ("ventas_netas", "margen", "margen_pct", "ticket_promedio"):
            for anio in py.index:
                self.assertAlmostEqual(sql.loc[anio, col], py.loc[anio, col], delta=0.011, msg=f"{col} {anio}")
        self.assertEqual(list(sql["pedidos"]), list(py["pedidos"]))

    def test_rfm_sql_igual_a_python(self):
        rfm = pd.read_csv(config.DATA_CLEAN / "cliente_rfm.csv")
        py = rfm.groupby("segmento_rfm").agg(clientes=("cliente_id", "size"), ventas=("monetario", "sum"))
        sql = self.sql["q10_rfm_segmentos"].set_index("segmento_rfm")
        self.assertEqual(sql["clientes"].to_dict(), py["clientes"].to_dict())
        for segmento in py.index:
            self.assertAlmostEqual(sql.loc[segmento, "ventas_netas"], py.loc[segmento, "ventas"], delta=0.05)

    def test_cohortes_sql_igual_a_python(self):
        py = cohortes(self.d)
        sql = self.sql["q09_cohortes_retencion"]
        for fila in sql.itertuples():
            self.assertAlmostEqual(fila.retencion_pct, py.loc[fila.cohorte, fila.mes_n], delta=0.006)

    def test_pareto(self):
        sql = self.sql["q06_pareto_clientes_deciles"]
        self.assertEqual(sql["clientes"].sum(), pareto_clientes(self.d)["clientes_compradores"])
        self.assertAlmostEqual(sql["ventas_netas"].sum(), self.d["venta_neta"].sum(), delta=0.1)


@unittest.skipUnless(os.getenv("NOVAMARKET_PG_DSN"), "define NOVAMARKET_PG_DSN para probar PostgreSQL")
class TestPostgresCoincideConSqlite(unittest.TestCase):
    def test_las_13_consultas_dan_lo_mismo(self):
        import psycopg2

        dsn = os.environ["NOVAMARKET_PG_DSN"]
        cargar_postgres(dsn, config.DATA_CLEAN, config.SQL_DIR)
        esperado = resultados_sqlite()
        consultas = leer_consultas(ROOT / "sql" / "postgresql" / "05_consultas.sql")
        self.assertEqual(list(consultas), list(esperado))

        def normalizar(v):
            if isinstance(v, decimal.Decimal):
                return float(v)
            return v.isoformat() if isinstance(v, dt.date) else v

        con = psycopg2.connect(dsn)
        try:
            with con.cursor() as cur:
                cur.execute("SET client_encoding TO 'UTF8'")
                cur.execute("SET search_path TO dw")
                for nombre, sql in consultas.items():
                    cur.execute(sql)
                    columnas = [c.name for c in cur.description]
                    filas = [[normalizar(v) for v in f] for f in cur.fetchall()]
                    columnas_ref, filas_ref = esperado[nombre]
                    self.assertEqual(columnas, columnas_ref, nombre)
                    self.assertEqual(len(filas), len(filas_ref), nombre)
                    for i, (a, b) in enumerate(zip(filas, filas_ref)):
                        for columna, x, y in zip(columnas, a, b):
                            donde = f"{nombre} fila {i} columna {columna}: {x!r} != {y!r}"
                            if isinstance(x, (int, float)) and isinstance(y, (int, float)):
                                # tolerancia por redondeo (NUMERIC exacto frente a REAL)
                                self.assertLessEqual(abs(x - y), 0.0201, donde)
                            else:
                                self.assertEqual(x, y, donde)
        finally:
            con.close()


if __name__ == "__main__":
    unittest.main()

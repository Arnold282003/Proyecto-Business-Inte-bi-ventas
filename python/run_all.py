"""Reproduce todo el proyecto de principio a fin.

Uso:  python python/run_all.py                 (datos, ETL, modelos y gráficos)
      python python/run_all.py --notebook      (además vuelve a ejecutar el notebook)
"""
from __future__ import annotations

import argparse
import subprocess
import sys

import config

PASOS = [
    ("Generación de datos sintéticos", ["python/generar_datos.py"]),
    ("ETL y carga en SQLite", ["python/run_etl.py"]),
    ("Segmentación RFM", ["python/modelo_rfm.py"]),
    ("Pronóstico de ventas", ["python/modelo_pronostico.py"]),
    ("Análisis exploratorio", ["python/eda.py"]),
    ("Consultas SQL", ["sql/sqlite/run_sqlite.py", "--exportar"]),
    ("Valores de control para Power BI", ["python/valores_control.py"]),
]


def main() -> None:
    config.preparar_consola()
    parser = argparse.ArgumentParser(description="Ejecuta el proyecto completo")
    parser.add_argument("--notebook", action="store_true", help="re-ejecutar el notebook")
    args = parser.parse_args()

    pasos = list(PASOS)
    if args.notebook:
        pasos.append(("Notebook", ["python/ejecutar_notebook.py"]))

    for i, (titulo, comando) in enumerate(pasos, 1):
        print(f"\n[{i}/{len(pasos)}] {titulo}", flush=True)
        subprocess.run([sys.executable, *comando], cwd=config.ROOT, check=True)
    print("\nProyecto reproducido correctamente.")


if __name__ == "__main__":
    main()

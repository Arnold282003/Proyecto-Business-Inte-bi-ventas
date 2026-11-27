"""Construye la base SQLite y ejecuta las consultas. SOLO biblioteca estándar.

Uso (desde cualquier carpeta):
  python sql/sqlite/run_sqlite.py                  # crea la base y muestra cada consulta
  python sql/sqlite/run_sqlite.py --exportar       # además guarda los resultados en CSV
  python sql/sqlite/run_sqlite.py --solo q07       # ejecuta solo las que empiezan por q07
"""
from __future__ import annotations

import argparse
import csv
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python"))

import config  # noqa: E402
from etl.cargar import cargar_sqlite  # noqa: E402


def leer_consultas(ruta: Path) -> dict[str, str]:
    """Separa el archivo en bloques según la marca '-- @consulta <nombre>'."""
    consultas: dict[str, list[str]] = {}
    actual = None
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if linea.startswith("-- @consulta "):
            actual = linea.split()[-1]
            consultas[actual] = []
        elif actual:
            consultas[actual].append(linea)
    return {nombre: "\n".join(lineas).strip() for nombre, lineas in consultas.items()}


def ejecutar(con: sqlite3.Connection, sql: str) -> tuple[list[str], list[tuple]]:
    cursor = con.execute(sql)
    return [d[0] for d in cursor.description], cursor.fetchall()


def mostrar(nombre: str, columnas: list[str], filas: list[tuple], maximo: int = 8) -> None:
    print(f"\n=== {nombre} ({len(filas)} filas) ===")
    tabla = [columnas] + [["" if v is None else str(v) for v in f] for f in filas[:maximo]]
    anchos = [max(len(fila[i]) for fila in tabla) for i in range(len(columnas))]
    for fila in tabla:
        print("  ".join(v.ljust(a) for v, a in zip(fila, anchos)))
    if len(filas) > maximo:
        print("  ...")


def main() -> None:
    config.preparar_consola()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--exportar", action="store_true", help="guardar resultados en docs/resultados/sql/")
    parser.add_argument("--solo", default="", help="prefijo de las consultas a ejecutar")
    args = parser.parse_args()

    if sqlite3.sqlite_version_info < (3, 25, 0):
        sys.exit(f"Se necesita SQLite 3.25+ (tienes {sqlite3.sqlite_version}). Actualiza Python.")

    conteos = cargar_sqlite(config.SQLITE_DB, config.DATA_CLEAN, config.SQL_DIR)
    print(f"Base creada: {config.SQLITE_DB} | filas: {conteos}")

    consultas = leer_consultas(config.SQL_DIR / "sqlite" / "05_consultas.sql")
    salida = config.DOCS_RESULTADOS / "sql"
    con = sqlite3.connect(config.SQLITE_DB)
    try:
        for nombre, sql in consultas.items():
            if not nombre.startswith(args.solo):
                continue
            columnas, filas = ejecutar(con, sql)
            mostrar(nombre, columnas, filas)
            if args.exportar:
                salida.mkdir(parents=True, exist_ok=True)
                with open(salida / f"{nombre}.csv", "w", encoding="utf-8", newline="") as f:
                    escritor = csv.writer(f, lineterminator="\n")
                    escritor.writerow(columnas)
                    escritor.writerows(filas)
    finally:
        con.close()


if __name__ == "__main__":
    main()

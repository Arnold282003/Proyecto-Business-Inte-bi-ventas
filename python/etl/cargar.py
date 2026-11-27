"""Carga a la base de datos (SQLite y PostgreSQL).

La lógica de modelado vive en los scripts de sql/; este módulo solo copia los CSV
limpios a las tablas de staging y ejecuta esos scripts en orden.

Este archivo usa ÚNICAMENTE la biblioteca estándar para SQLite, de modo que
sql/sqlite/run_sqlite.py funciona sin instalar paquetes.
"""
from __future__ import annotations

import csv
import sqlite3
from pathlib import Path

# CSV limpio -> tabla de staging
STAGING = {
    "dim_fecha": "fecha",
    "dim_cliente": "cliente",
    "dim_producto": "producto",
    "dim_tienda": "tienda",
    "fact_ventas": "ventas",
}
TABLAS_MODELO = list(STAGING)


def _script(sql_dir: Path, dialecto: str, nombre: str) -> str:
    return (sql_dir / dialecto / nombre).read_text(encoding="utf-8")


def cargar_sqlite(ruta_db: Path, carpeta_csv: Path, sql_dir: Path) -> dict[str, int]:
    """(Re)crea la base SQLite completa y devuelve el número de filas por tabla."""
    ruta_db.parent.mkdir(parents=True, exist_ok=True)
    ruta_db.unlink(missing_ok=True)
    con = sqlite3.connect(ruta_db)
    try:
        con.execute("PRAGMA foreign_keys = ON")
        con.executescript(_script(sql_dir, "sqlite", "01_esquema.sql"))
        for archivo, tabla in STAGING.items():
            with open(carpeta_csv / f"{archivo}.csv", encoding="utf-8", newline="") as f:
                lector = csv.reader(f)
                columnas = next(lector)
                marcadores = ",".join("?" * len(columnas))
                con.executemany(
                    f"INSERT INTO stg_{tabla} ({','.join(columnas)}) VALUES ({marcadores})", lector)
        con.executescript(_script(sql_dir, "sqlite", "03_carga_modelo.sql"))
        con.executescript(_script(sql_dir, "sqlite", "04_vistas.sql"))
        con.commit()
        if con.execute("PRAGMA foreign_key_check").fetchall():
            raise RuntimeError("SQLite detectó claves foráneas huérfanas")
        conteos = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in TABLAS_MODELO}
        con.execute("VACUUM")
    finally:
        con.close()
    return conteos


def cargar_postgres(dsn: str, carpeta_csv: Path, sql_dir: Path) -> dict[str, int]:
    """Carga en PostgreSQL (esquemas stg y dw). Requiere psycopg2-binary.

    ATENCIÓN: borra y vuelve a crear los esquemas `stg` y `dw` de la base indicada.
    """
    import psycopg2  # import diferido: no es necesario para SQLite

    con = psycopg2.connect(dsn)
    try:
        with con, con.cursor() as cur:  # una sola transacción: todo o nada
            cur.execute("SET client_encoding TO 'UTF8'")
            cur.execute(_script(sql_dir, "postgresql", "01_esquema.sql"))
            for archivo, tabla in STAGING.items():
                with open(carpeta_csv / f"{archivo}.csv", encoding="utf-8", newline="") as f:
                    columnas = f.readline().strip()
                    f.seek(0)
                    cur.copy_expert(
                        f"COPY stg.{tabla} ({columnas}) FROM STDIN WITH (FORMAT csv, HEADER true)", f)
            cur.execute(_script(sql_dir, "postgresql", "03_carga_modelo.sql"))
            cur.execute(_script(sql_dir, "postgresql", "04_vistas.sql"))
            conteos = {}
            for t in TABLAS_MODELO:
                cur.execute(f"SELECT COUNT(*) FROM dw.{t}")
                conteos[t] = cur.fetchone()[0]
    finally:
        con.close()
    return conteos

"""Extracción: lee los CSV crudos sin interpretar tipos (todo como texto)."""
from __future__ import annotations

from pathlib import Path

import pandas as pd


def _leer(ruta: Path) -> pd.DataFrame:
    # dtype=str y keep_default_na=False: la limpieza decide qué es nulo, no pandas
    return pd.read_csv(ruta, dtype=str, keep_default_na=False, encoding="utf-8")


def extraer(carpeta: Path) -> dict[str, pd.DataFrame]:
    """Devuelve las tablas crudas. Las ventas anuales se unen en una sola."""
    archivos_ventas = sorted(carpeta.glob("ventas_raw_*.csv"))
    if not archivos_ventas:
        raise FileNotFoundError(
            f"No hay archivos ventas_raw_*.csv en {carpeta}. Ejecuta primero python/generar_datos.py")
    return {
        "clientes": _leer(carpeta / "clientes_raw.csv"),
        "productos": _leer(carpeta / "productos_raw.csv"),
        "tiendas": _leer(carpeta / "tiendas_raw.csv"),
        "ventas": pd.concat([_leer(r) for r in archivos_ventas], ignore_index=True),
    }

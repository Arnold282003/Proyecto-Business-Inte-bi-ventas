"""Rutas y parámetros compartidos por todos los scripts del proyecto."""
from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

DATA_RAW = ROOT / "data" / "raw"          # datos "sucios" (entrada del ETL)
DATA_CLEAN = ROOT / "data" / "clean"      # datos limpios (salida del ETL)
DATA_QUALITY = ROOT / "data" / "quality"  # reporte de calidad y filas rechazadas
SQLITE_DB = ROOT / "data" / "novamarket.db"

SQL_DIR = ROOT / "sql"
DOCS_IMG = ROOT / "docs" / "img"
DOCS_RESULTADOS = ROOT / "docs" / "resultados"

SEMILLA = 42                      # semilla fija: mismos datos en cada ejecución
FECHA_INICIO = date(2023, 1, 1)
FECHA_FIN = date(2025, 12, 31)


def preparar_consola() -> None:
    """Fuerza UTF-8 en la consola (evita errores de acentos en Windows)."""
    for flujo in (sys.stdout, sys.stderr):
        if hasattr(flujo, "reconfigure"):
            flujo.reconfigure(encoding="utf-8", errors="replace")

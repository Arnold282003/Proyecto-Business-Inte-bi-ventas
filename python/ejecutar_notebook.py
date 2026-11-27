"""Ejecuta el notebook de arriba abajo y guarda sus salidas.

Uso:  python python/ejecutar_notebook.py
"""
from __future__ import annotations

import asyncio
import sys

import nbformat
from nbclient import NotebookClient

import config

RUTA = config.ROOT / "notebooks" / "01_eda_conclusiones.ipynb"


def main() -> None:
    config.preparar_consola()
    if sys.platform == "win32":  # evita un aviso de pyzmq en Windows
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    cuaderno = nbformat.read(RUTA, as_version=4)
    NotebookClient(cuaderno, timeout=600, kernel_name="python3",
                   resources={"metadata": {"path": str(RUTA.parent)}}).execute()
    # los metadatos de tiempos de ejecución cambian en cada corrida y ensucian el historial de git
    for celda in cuaderno.cells:
        celda.metadata.pop("execution", None)
    nbformat.write(cuaderno, RUTA)
    print(f"Notebook ejecutado sin errores: {RUTA.relative_to(config.ROOT).as_posix()}")


if __name__ == "__main__":
    main()

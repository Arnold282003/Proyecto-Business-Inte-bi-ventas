"""Pipeline ETL completo: extraer -> limpiar -> validar -> exportar -> cargar.

Uso:
  python python/run_etl.py                    # CSV limpios + base SQLite
  python python/run_etl.py --postgres "host=localhost port=5432 dbname=novamarket user=postgres"
La contraseña de PostgreSQL conviene pasarla con la variable de entorno PGPASSWORD.
"""
from __future__ import annotations

import argparse
import json

import config
from etl.cargar import cargar_postgres, cargar_sqlite
from etl.extraer import extraer
from etl.limpiar import limpiar
from etl.validar import exigir, validar


def exportar_csv(tablas) -> None:
    config.DATA_CLEAN.mkdir(parents=True, exist_ok=True)
    for nombre, tabla in tablas.items():
        tabla.to_csv(config.DATA_CLEAN / f"{nombre}.csv", index=False, encoding="utf-8",
                     lineterminator="\n", date_format="%Y-%m-%d")


def guardar_reporte(log, validaciones, rechazadas) -> None:
    config.DATA_QUALITY.mkdir(parents=True, exist_ok=True)
    rechazadas.to_csv(config.DATA_QUALITY / "ventas_rechazadas.csv", index=False,
                      encoding="utf-8", lineterminator="\n")
    (config.DATA_QUALITY / "reporte_calidad.json").write_text(
        json.dumps({"limpieza": log, "validaciones": validaciones}, ensure_ascii=False, indent=2),
        encoding="utf-8", newline="\n")

    lineas = ["# Reporte de calidad de datos", "", "Generado por `python/run_etl.py`.", "",
              "## Limpieza", "", "| Métrica | Filas |", "|---|---:|"]
    lineas += [f"| {k.replace('_', ' ')} | {v:,} |" for k, v in log.items()]
    lineas += ["", f"Total de filas de venta en cuarentena: **{len(rechazadas):,}** "
               "(detalle en `ventas_rechazadas.csv`).", "",
               "## Validaciones posteriores a la limpieza", "",
               "| Validación | Filas con error | Resultado |", "|---|---:|---|"]
    lineas += [f"| {r['validacion']} | {r['filas_con_error']} | {'OK' if r['ok'] else 'FALLA'} |"
               for r in validaciones]
    (config.DATA_QUALITY / "reporte_calidad.md").write_text(
        "\n".join(lineas) + "\n", encoding="utf-8", newline="\n")


def main() -> None:
    config.preparar_consola()
    parser = argparse.ArgumentParser(description="ETL de NovaMarket")
    parser.add_argument("--postgres", metavar="DSN", help="además carga en PostgreSQL (cadena de conexión)")
    args = parser.parse_args()

    print("1/5 Extracción")
    crudo = extraer(config.DATA_RAW)

    print("2/5 Limpieza")
    tablas, rechazadas, log = limpiar(crudo, config.FECHA_INICIO, config.FECHA_FIN)

    print("3/5 Validaciones de calidad")
    validaciones = validar(tablas)
    guardar_reporte(log, validaciones, rechazadas)  # se guarda aunque algo falle
    exigir(validaciones)
    print(f"    {len(validaciones)} validaciones superadas; {len(rechazadas):,} filas en cuarentena")

    print("4/5 Exportación de CSV limpios")
    exportar_csv(tablas)

    print("5/5 Carga a base de datos")
    conteos = cargar_sqlite(config.SQLITE_DB, config.DATA_CLEAN, config.SQL_DIR)
    print(f"    SQLite -> {config.SQLITE_DB.relative_to(config.ROOT).as_posix()}: {conteos}")
    if args.postgres:
        conteos_pg = cargar_postgres(args.postgres, config.DATA_CLEAN, config.SQL_DIR)
        print(f"    PostgreSQL: {conteos_pg}")
        if conteos_pg != conteos:
            raise RuntimeError("PostgreSQL y SQLite no tienen el mismo número de filas")
    print("ETL terminado correctamente.")


if __name__ == "__main__":
    main()

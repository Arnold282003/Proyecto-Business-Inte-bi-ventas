"""Limpieza y transformación.

Reglas de negocio:
  * Textos: sin espacios sobrantes y homologados contra catálogos de referencia.
  * Fechas: se aceptan AAAA-MM-DD, DD/MM/AAAA y AAAA/MM/DD.
  * Importes: se aceptan '1234.50', '$1,234.50' y '1234,50'.
  * Descuento: '0.15', '15%' y '15' significan 15 %. Vacío significa 0 %.
  * Costo unitario vacío: se imputa con la mediana del mismo producto y mes
    (si no existe, del mismo producto y año) y se marca con costo_imputado = 1.
  * Filas de venta imposibles se envían a cuarentena con su motivo (no se corrigen).
"""
from __future__ import annotations

import unicodedata
from collections import OrderedDict

import numpy as np
import pandas as pd

SEGMENTOS = {"consumidor": "Consumidor", "consumidor final": "Consumidor",
             "pequena empresa": "Pequeña empresa", "pyme": "Pequeña empresa",
             "corporativo": "Corporativo", "corp.": "Corporativo"}
REGIONES = ["Centro", "Norte", "Sur", "Oriente"]
CIUDADES = ["Villa Central", "Santa Aurora", "Puerto Almendro", "San Jacinto",
            "Lago Sereno", "Monte Claro", "Río Dorado", "Nueva Esperanza"]
CATEGORIAS = ["Tecnología", "Electrohogar", "Muebles", "Hogar y Decoración", "Oficina y Papelería"]
CANALES_TIENDA = {"online": "Online", "on-line": "Online", "tienda fisica": "Tienda física"}

# Un precio de venta fuera de este rango respecto al precio de lista es un error de captura
RATIO_PRECIO_MIN, RATIO_PRECIO_MAX = 0.5, 3.0

MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto",
         "Septiembre", "Octubre", "Noviembre", "Diciembre"]
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]


# ---------------------------------------------------------------------------
# Funciones elementales (reutilizables y probadas en tests/)
# ---------------------------------------------------------------------------
def clave(texto: str) -> str:
    """Clave de comparación: minúsculas, sin acentos y con espacios simples."""
    sin_acentos = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return " ".join(sin_acentos.lower().split())


def espacios(serie: pd.Series) -> pd.Series:
    return serie.str.strip().str.replace(r"\s+", " ", regex=True)


def homologar(serie: pd.Series, mapa: dict[str, str], campo: str) -> pd.Series:
    """Convierte variantes de escritura al valor oficial; falla si hay un valor desconocido."""
    resultado = serie.map(lambda v: mapa.get(clave(v)))
    if resultado.isna().any():
        desconocidos = sorted(serie[resultado.isna()].unique())[:10]
        raise ValueError(f"Valores no reconocidos en {campo}: {desconocidos}")
    return resultado


def _catalogo(valores: list[str]) -> dict[str, str]:
    return {clave(v): v for v in valores}


def a_fecha(serie: pd.Series) -> pd.Series:
    """Convierte los tres formatos admitidos; lo demás queda como NaT."""
    texto = serie.str.strip()
    resultado = pd.Series(pd.NaT, index=serie.index, dtype="datetime64[ns]")
    for patron, formato in ((r"^\d{4}-\d{2}-\d{2}$", "%Y-%m-%d"),
                            (r"^\d{2}/\d{2}/\d{4}$", "%d/%m/%Y"),
                            (r"^\d{4}/\d{2}/\d{2}$", "%Y/%m/%d")):
        mascara = texto.str.match(patron)
        resultado[mascara] = pd.to_datetime(texto[mascara], format=formato, errors="coerce")
    return resultado


def a_importe(serie: pd.Series) -> pd.Series:
    texto = serie.str.replace(r"[$\s]", "", regex=True)
    coma_decimal = texto.str.match(r"^-?\d+,\d{1,2}$")
    texto = texto.where(~coma_decimal, texto.str.replace(",", ".", regex=False))
    texto = texto.str.replace(",", "", regex=False)  # separador de miles
    return pd.to_numeric(texto, errors="coerce")


def a_descuento(serie: pd.Series) -> pd.Series:
    texto = serie.str.strip()
    es_porcentaje = texto.str.endswith("%")
    numero = pd.to_numeric(texto.str.rstrip("%"), errors="coerce")
    numero = numero.where(~(es_porcentaje | (numero > 1)), numero / 100)
    numero = numero.mask(texto == "", 0.0)
    return numero.round(4)


def a_codigo(serie: pd.Series) -> pd.Series:
    return serie.str.strip().str.upper()


# ---------------------------------------------------------------------------
# Dimensiones
# ---------------------------------------------------------------------------
def limpiar_clientes(crudo: pd.DataFrame, log: OrderedDict) -> pd.DataFrame:
    df = crudo.rename(columns={"id_cliente": "cliente_id"}).copy()
    df["cliente_id"] = a_codigo(df["cliente_id"])
    log["clientes_duplicados_eliminados"] = int(df["cliente_id"].duplicated().sum())
    df = df.drop_duplicates("cliente_id", keep="first")  # se conserva el registro original

    df["nombre"] = espacios(df["nombre"]).str.title()
    df["email"] = df["email"].str.strip().str.lower()
    log["clientes_sin_email"] = int((df["email"] == "").sum())
    log["clientes_segmento_homologado"] = int((~df["segmento"].isin(SEGMENTOS.values())).sum())
    df["segmento"] = homologar(df["segmento"], SEGMENTOS, "segmento")
    df["region"] = homologar(df["region"], _catalogo(REGIONES), "region de cliente")
    df["ciudad"] = homologar(df["ciudad"], _catalogo(CIUDADES), "ciudad de cliente")
    df["fecha_alta"] = a_fecha(df["fecha_alta"])
    log["clientes_sin_canal_captacion"] = int((df["canal_captacion"] == "").sum())
    df["canal_captacion"] = df["canal_captacion"].replace("", "Desconocido")
    return df.sort_values("cliente_id").reset_index(drop=True)


def limpiar_productos(crudo: pd.DataFrame, log: OrderedDict) -> pd.DataFrame:
    df = crudo.rename(columns={"id_producto": "producto_id"}).copy()
    df["producto_id"] = a_codigo(df["producto_id"])
    log["productos_duplicados_eliminados"] = int(df["producto_id"].duplicated().sum())
    df = df.drop_duplicates("producto_id", keep="first")

    df["nombre"] = espacios(df["nombre"])
    log["productos_categoria_homologada"] = int((~df["categoria"].isin(CATEGORIAS)).sum())
    df["categoria"] = homologar(df["categoria"], _catalogo(CATEGORIAS), "categoria")
    df["subcategoria"] = espacios(df["subcategoria"])

    # La marca vacía se recupera buscando una marca conocida dentro del nombre
    marcas = sorted(set(df.loc[df["marca"] != "", "marca"]))
    sin_marca = df["marca"] == ""
    log["productos_marca_recuperada"] = int(sin_marca.sum())
    df.loc[sin_marca, "marca"] = df.loc[sin_marca, "nombre"].map(
        lambda n: next((m for m in marcas if m in n.split()), "Sin marca"))

    for col in ("precio_lista", "costo_estandar"):
        df[col] = a_importe(df[col])
    return df.sort_values("producto_id").reset_index(drop=True)


def limpiar_tiendas(crudo: pd.DataFrame, log: OrderedDict) -> pd.DataFrame:
    df = crudo.rename(columns={"id_tienda": "tienda_id"}).copy()
    df["tienda_id"] = a_codigo(df["tienda_id"])
    df = df.drop_duplicates("tienda_id")
    df["nombre"] = espacios(df["nombre"])
    df["region"] = homologar(df["region"], _catalogo(REGIONES), "region de tienda")
    df["ciudad"] = homologar(df["ciudad"], _catalogo(CIUDADES), "ciudad de tienda")
    log["tiendas_canal_homologado"] = int((~df["canal"].isin(CANALES_TIENDA.values())).sum())
    df["canal"] = homologar(df["canal"], CANALES_TIENDA, "canal")
    df["fecha_apertura"] = a_fecha(df["fecha_apertura"])
    df["metros_cuadrados"] = pd.to_numeric(df["metros_cuadrados"], errors="coerce").astype("Int64")
    return df.sort_values("tienda_id").reset_index(drop=True)


# ---------------------------------------------------------------------------
# Hechos
# ---------------------------------------------------------------------------
def limpiar_ventas(crudo: pd.DataFrame, clientes: pd.DataFrame, productos: pd.DataFrame,
                   tiendas: pd.DataFrame, fecha_min, fecha_max,
                   log: OrderedDict) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Devuelve (ventas_limpias, filas_rechazadas)."""
    df = pd.DataFrame({
        "venta_id": pd.to_numeric(crudo["id_linea"], errors="raise").astype("int64"),
        "pedido_id": a_codigo(crudo["id_pedido"]),
        "fecha": a_fecha(crudo["fecha"]),
        "cliente_id": a_codigo(crudo["id_cliente"]),
        "producto_id": a_codigo(crudo["id_producto"]),
        "tienda_id": a_codigo(crudo["id_tienda"]),
        "cantidad": pd.to_numeric(crudo["cantidad"], errors="coerce"),
        "precio_unitario": a_importe(crudo["precio_unitario"]),
        "descuento_pct": a_descuento(crudo["descuento"]),
        "costo_unitario": a_importe(crudo["costo_unitario"]),
    })

    # 1) Duplicados: mismo identificador de línea y mismos datos
    exactos = df.duplicated(keep="first")
    log["ventas_duplicadas_eliminadas"] = int(exactos.sum())
    df, crudo = df[~exactos], crudo[~exactos]
    if df["venta_id"].duplicated().any():
        raise ValueError("Hay id_linea repetidos con datos distintos: revisar la fuente")

    # 2) Cuarentena: la primera regla incumplida define el motivo
    precio_lista = df["producto_id"].map(productos.set_index("producto_id")["precio_lista"])
    ratio = df["precio_unitario"] / precio_lista
    fecha_texto = crudo["fecha"].str.strip()
    reglas = [
        ("fecha_vacia", fecha_texto == ""),
        ("fecha_invalida", df["fecha"].isna()),
        ("fecha_fuera_de_rango", (df["fecha"] < pd.Timestamp(fecha_min)) | (df["fecha"] > pd.Timestamp(fecha_max))),
        ("cantidad_no_positiva", ~(df["cantidad"] > 0)),
        ("cantidad_no_entera", df["cantidad"] % 1 != 0),
        ("cliente_inexistente", ~df["cliente_id"].isin(clientes["cliente_id"])),
        ("producto_inexistente", ~df["producto_id"].isin(productos["producto_id"])),
        ("tienda_inexistente", ~df["tienda_id"].isin(tiendas["tienda_id"])),
        ("precio_faltante", df["precio_unitario"].isna()),
        ("precio_atipico", (ratio > RATIO_PRECIO_MAX) | (ratio < RATIO_PRECIO_MIN)),
        ("descuento_invalido", ~df["descuento_pct"].between(0, 0.9)),
    ]
    motivo = pd.Series("", index=df.index)
    for nombre, mascara in reglas:
        motivo[(motivo == "") & mascara.fillna(False)] = nombre

    rechazadas = crudo[motivo != ""].copy()
    rechazadas.insert(0, "motivo_rechazo", motivo[motivo != ""])
    for nombre, _ in reglas:
        log[f"rechazo_{nombre}"] = int((motivo == nombre).sum())
    df = df[motivo == ""].copy()

    # 3) Imputación del costo faltante
    faltan = df["costo_unitario"].isna()
    periodo = df["fecha"].dt.to_period("M")
    mediana_mes = df.groupby(["producto_id", periodo])["costo_unitario"].transform("median")
    mediana_anio = df.groupby(["producto_id", df["fecha"].dt.year])["costo_unitario"].transform("median")
    df["costo_unitario"] = df["costo_unitario"].fillna(mediana_mes).fillna(mediana_anio)
    df["costo_imputado"] = faltan.astype(int)
    log["ventas_costo_imputado"] = int(faltan.sum())

    # 4) Columnas calculadas (se redondean a centavos una sola vez, aquí)
    df["cantidad"] = df["cantidad"].astype("int64")
    df["venta_bruta"] = (df["cantidad"] * df["precio_unitario"]).round(2)
    df["descuento_monto"] = (df["venta_bruta"] * df["descuento_pct"]).round(2)
    df["venta_neta"] = (df["venta_bruta"] - df["descuento_monto"]).round(2)
    df["costo_total"] = (df["cantidad"] * df["costo_unitario"]).round(2)
    df["margen"] = (df["venta_neta"] - df["costo_total"]).round(2)

    columnas = ["venta_id", "pedido_id", "fecha", "cliente_id", "producto_id", "tienda_id", "cantidad",
                "precio_unitario", "descuento_pct", "costo_unitario", "venta_bruta", "descuento_monto",
                "venta_neta", "costo_total", "margen", "costo_imputado"]
    return df[columnas].sort_values("venta_id").reset_index(drop=True), rechazadas.reset_index(drop=True)


def construir_calendario(fecha_min, fecha_max) -> pd.DataFrame:
    fechas = pd.date_range(fecha_min, fecha_max, freq="D")
    nombre_mes = [MESES[m - 1] for m in fechas.month]
    return pd.DataFrame({
        "fecha": fechas,
        "fecha_key": fechas.strftime("%Y%m%d").astype(int),
        "anio": fechas.year,
        "trimestre": fechas.quarter,
        "nombre_trimestre": [f"T{q}" for q in fechas.quarter],
        "mes": fechas.month,
        "nombre_mes": nombre_mes,
        "mes_corto": [n[:3] for n in nombre_mes],
        "anio_mes": fechas.strftime("%Y-%m"),
        "semana_iso": fechas.isocalendar().week.to_numpy().astype(int),
        "dia": fechas.day,
        "dia_semana": fechas.dayofweek + 1,
        "nombre_dia": [DIAS[d] for d in fechas.dayofweek],
        "es_fin_semana": np.where(fechas.dayofweek >= 5, 1, 0),
    })


def limpiar(crudo: dict[str, pd.DataFrame], fecha_min, fecha_max):
    """Orquesta la limpieza. Devuelve (tablas_modelo, rechazadas, log)."""
    log: OrderedDict = OrderedDict()
    log["filas_crudas_clientes"] = len(crudo["clientes"])
    log["filas_crudas_productos"] = len(crudo["productos"])
    log["filas_crudas_ventas"] = len(crudo["ventas"])

    clientes = limpiar_clientes(crudo["clientes"], log)
    productos = limpiar_productos(crudo["productos"], log)
    tiendas = limpiar_tiendas(crudo["tiendas"], log)
    ventas, rechazadas = limpiar_ventas(crudo["ventas"], clientes, productos, tiendas,
                                        fecha_min, fecha_max, log)
    log["filas_limpias_clientes"] = len(clientes)
    log["filas_limpias_productos"] = len(productos)
    log["filas_limpias_ventas"] = len(ventas)

    tablas = {"dim_fecha": construir_calendario(fecha_min, fecha_max), "dim_cliente": clientes,
              "dim_producto": productos, "dim_tienda": tiendas, "fact_ventas": ventas}
    return tablas, rechazadas, log

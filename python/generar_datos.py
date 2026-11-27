"""Generador de datos sintéticos de NovaMarket (empresa ficticia).

Funciona en dos pasos:
  1. `generar_verdad()` crea las tablas "perfectas" en memoria.
  2. `ensuciar()` les inyecta problemas de calidad típicos y escribe data/raw/.

El ETL solo lee data/raw/. Las pruebas (tests/) usan la "verdad" para comprobar
que la limpieza recupera exactamente los registros válidos.

Uso:  python python/generar_datos.py
"""
from __future__ import annotations

import unicodedata

import numpy as np
import pandas as pd

import config

# ---------------------------------------------------------------------------
# Catálogos
# ---------------------------------------------------------------------------
NOMBRES = [
    "Ana", "Luis", "María", "Carlos", "Lucía", "Jorge", "Sofía", "Diego", "Valeria", "Andrés",
    "Camila", "Mateo", "Daniela", "Sebastián", "Paula", "Javier", "Gabriela", "Martín", "Fernanda", "Nicolás",
    "Elena", "Ricardo", "Isabel", "Hugo", "Adriana", "Tomás", "Natalia", "Emilio", "Carolina", "Álvaro",
    "Renata", "Iván", "Patricia", "Óscar", "Julia", "Raúl", "Mónica", "Pablo", "Teresa", "Víctor",
]
APELLIDOS = [
    "García", "Rodríguez", "Martínez", "López", "González", "Pérez", "Sánchez", "Ramírez", "Torres", "Flores",
    "Rivera", "Gómez", "Díaz", "Vargas", "Castillo", "Romero", "Herrera", "Medina", "Aguilar", "Vega",
    "Rojas", "Navarro", "Campos", "Cabrera", "Salazar", "Mendoza", "Paredes", "Fuentes", "Cordero", "Ibáñez",
    "Molina", "Ortega", "Delgado", "Núñez", "Silva", "Contreras", "Guerrero", "Ríos", "Cárdenas", "Soto",
]

# region: (peso de clientes, ciudades)
REGIONES = {
    "Centro": (0.45, ["Villa Central", "Santa Aurora"]),
    "Norte": (0.25, ["Puerto Almendro", "San Jacinto"]),
    "Sur": (0.20, ["Lago Sereno", "Monte Claro"]),
    "Oriente": (0.10, ["Río Dorado", "Nueva Esperanza"]),
}

# (id, nombre, ciudad, region, canal, apertura, m2, peso relativo)
TIENDAS = [
    ("T01", "NovaMarket Plaza Central", "Villa Central", "Centro", "Tienda física", "2018-03-12", 1450, 1.45),
    ("T02", "NovaMarket Alameda", "Villa Central", "Centro", "Tienda física", "2019-07-01", 980, 1.05),
    ("T03", "NovaMarket Aurora Mall", "Santa Aurora", "Centro", "Tienda física", "2020-02-17", 1100, 1.10),
    ("T04", "NovaMarket Mercado Viejo", "Santa Aurora", "Centro", "Tienda física", "2021-05-03", 620, 0.65),
    ("T05", "NovaMarket Parque Empresarial", "Villa Central", "Centro", "Tienda física", "2022-01-10", 760, 0.75),
    ("T06", "NovaMarket Bahía", "Puerto Almendro", "Norte", "Tienda física", "2018-11-05", 1200, 1.25),
    ("T07", "NovaMarket Muelle", "Puerto Almendro", "Norte", "Tienda física", "2021-09-20", 640, 0.70),
    ("T08", "NovaMarket San Jacinto", "San Jacinto", "Norte", "Tienda física", "2019-04-15", 870, 0.90),
    ("T09", "NovaMarket Lago", "Lago Sereno", "Sur", "Tienda física", "2018-08-27", 1050, 1.15),
    ("T10", "NovaMarket Monte Claro", "Monte Claro", "Sur", "Tienda física", "2020-10-12", 830, 0.85),
    ("T11", "NovaMarket Sendero", "Monte Claro", "Sur", "Tienda física", "2022-06-06", 540, 0.55),
    ("T12", "NovaMarket Río Dorado", "Río Dorado", "Oriente", "Tienda física", "2021-03-08", 900, 1.00),
    ("T13", "NovaMarket Esperanza", "Nueva Esperanza", "Oriente", "Tienda física", "2024-06-01", 780, 0.90),
    ("T14", "NovaMarket Online Centro", "Villa Central", "Centro", "Online", "2020-04-01", None, 1.0),
    ("T15", "NovaMarket Online Norte", "Puerto Almendro", "Norte", "Online", "2020-04-01", None, 1.0),
    ("T16", "NovaMarket Online Sur", "Lago Sereno", "Sur", "Online", "2020-04-01", None, 1.0),
    ("T17", "NovaMarket Online Oriente", "Río Dorado", "Oriente", "Online", "2020-04-01", None, 1.0),
]

# categoria -> subcategoria: (singular, n_productos, precio_min, precio_max, margen_bruto_lista, popularidad)
CATALOGO = {
    "Tecnología": {
        "Laptops": ("Laptop", 12, 520, 1450, 0.17, 0.30),
        "Monitores": ("Monitor", 10, 140, 480, 0.21, 0.40),
        "Audio": ("Audífonos", 10, 25, 260, 0.36, 0.70),
        "Accesorios": ("Accesorio", 16, 9, 85, 0.48, 1.30),
    },
    "Electrohogar": {
        "Cocina": ("Electrodoméstico de cocina", 12, 35, 380, 0.29, 0.65),
        "Limpieza": ("Aspiradora", 8, 60, 460, 0.28, 0.35),
        "Climatización": ("Ventilador/Calefactor", 8, 45, 520, 0.27, 0.35),
    },
    "Muebles": {
        "Sillas": ("Silla", 10, 55, 340, 0.40, 0.45),
        "Escritorios": ("Escritorio", 8, 90, 430, 0.36, 0.30),
        "Almacenamiento": ("Estantería", 8, 40, 240, 0.38, 0.35),
    },
    "Hogar y Decoración": {
        "Iluminación": ("Lámpara", 10, 14, 120, 0.50, 0.70),
        "Textiles": ("Textil", 10, 10, 85, 0.52, 0.75),
        "Decoración": ("Adorno", 10, 8, 75, 0.55, 0.70),
    },
    "Oficina y Papelería": {
        "Papelería": ("Set de papelería", 14, 3, 28, 0.45, 1.10),
        "Organización": ("Organizador", 10, 5, 48, 0.46, 0.75),
        "Impresión": ("Impresora", 8, 70, 290, 0.22, 0.35),
    },
}
MARCAS = ["Norvik", "Lumo", "Tecnix", "Aurora", "Praxis", "Vértice", "Kaisen", "Orbita"]

SEGMENTOS = ["Consumidor", "Pequeña empresa", "Corporativo"]
PESO_SEGMENTO = [0.70, 0.20, 0.10]
CANALES_CAPTACION = ["Redes sociales", "Tienda", "Recomendación", "Buscador", "Email"]

# Multiplicador de preferencia de categoría según segmento
AFINIDAD = {
    "Consumidor": {"Tecnología": 1.0, "Electrohogar": 1.25, "Muebles": 0.75, "Hogar y Decoración": 1.35, "Oficina y Papelería": 0.65},
    "Pequeña empresa": {"Tecnología": 1.1, "Electrohogar": 0.75, "Muebles": 1.25, "Hogar y Decoración": 0.65, "Oficina y Papelería": 1.6},
    "Corporativo": {"Tecnología": 1.45, "Electrohogar": 0.45, "Muebles": 1.6, "Hogar y Decoración": 0.40, "Oficina y Papelería": 1.75},
}

NIVELES_DESCUENTO = np.array([0.00, 0.05, 0.10, 0.15, 0.20, 0.30])

# Estacionalidad (índice mensual) y efecto del día de la semana (0 = lunes)
ESTACIONALIDAD = {1: 0.84, 2: 0.80, 3: 0.95, 4: 0.92, 5: 1.05, 6: 0.97,
                  7: 1.12, 8: 0.96, 9: 0.94, 10: 1.02, 11: 1.28, 12: 1.52}
EFECTO_DIA = [0.95, 0.94, 0.99, 1.01, 1.15, 1.22, 0.74]
PEDIDOS_BASE_DIA = {2023: 28.0, 2024: 32.5, 2025: 35.5}

# Ajuste anual de precio y costo (el costo de Tecnología sube más en 2025)
AJUSTE_PRECIO = {2023: 1.000, 2024: 1.030, 2025: 1.055}
AJUSTE_COSTO = {2023: 1.000, 2024: 1.031, 2025: 1.060}
AJUSTE_COSTO_TECNOLOGIA = {2023: 1.000, 2024: 1.035, 2025: 1.085}


def _sin_acentos(texto: str) -> str:
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()


# ---------------------------------------------------------------------------
# 1. Datos "verdaderos"
# ---------------------------------------------------------------------------
def generar_tiendas() -> pd.DataFrame:
    cols = ["tienda_id", "nombre", "ciudad", "region", "canal", "fecha_apertura", "metros_cuadrados", "peso"]
    df = pd.DataFrame(TIENDAS, columns=cols)
    df["fecha_apertura"] = pd.to_datetime(df["fecha_apertura"])
    df["metros_cuadrados"] = df["metros_cuadrados"].astype("Int64")
    return df


def generar_productos(rng: np.random.Generator) -> pd.DataFrame:
    filas = []
    numero = 1
    for categoria, subcategorias in CATALOGO.items():
        for sub, (singular, n, pmin, pmax, margen, popularidad) in subcategorias.items():
            for i in range(n):
                marca = str(rng.choice(MARCAS))
                # precios distribuidos en escala logarítmica (más productos económicos)
                precio = float(np.exp(rng.uniform(np.log(pmin), np.log(pmax))))
                precio = round(precio, 0) - 0.01 if precio > 10 else round(precio, 2)
                margen_real = float(np.clip(rng.normal(margen, 0.025), 0.12, 0.62))
                filas.append({
                    "producto_id": f"P{numero:04d}",
                    "nombre": f"{singular} {marca} {sub[:2].upper()}-{100 + i * 7}",
                    "categoria": categoria,
                    "subcategoria": sub,
                    "marca": marca,
                    "precio_lista": round(precio, 2),
                    "costo_estandar": round(precio * (1 - margen_real), 2),
                    # popularidad tipo "cola larga": pocos productos venden mucho
                    "peso": popularidad / n * float(rng.lognormal(0, 0.65)),
                })
                numero += 1
    return pd.DataFrame(filas)


def generar_clientes(rng: np.random.Generator, n: int = 4200) -> pd.DataFrame:
    inicio = pd.Timestamp(config.FECHA_INICIO)
    dias_periodo = (pd.Timestamp(config.FECHA_FIN) - inicio).days
    n_previos = int(n * 0.38)  # clientes que ya existían antes de 2023

    # Altas previas (2020-2022) y altas nuevas durante el periodo, con leve crecimiento
    altas_previas = inicio - pd.to_timedelta(rng.integers(1, 1000, n_previos), unit="D")
    desplazamiento = (rng.beta(1.08, 1.0, n - n_previos) * (dias_periodo - 20)).astype(int)
    altas_nuevas = inicio + pd.to_timedelta(desplazamiento, unit="D")
    altas = pd.Series(list(altas_previas) + list(altas_nuevas)).sort_values().reset_index(drop=True)

    regiones = list(REGIONES)
    region = rng.choice(regiones, n, p=[REGIONES[r][0] for r in regiones])
    segmento = rng.choice(SEGMENTOS, n, p=PESO_SEGMENTO)
    ciudad = [str(rng.choice(REGIONES[r][1])) for r in region]

    filas = []
    for i in range(n):
        nombre = f"{rng.choice(NOMBRES)} {rng.choice(APELLIDOS)} {rng.choice(APELLIDOS)}"
        partes = _sin_acentos(nombre).lower().split()
        filas.append({
            "cliente_id": f"C{i + 1:05d}",
            "nombre": nombre,
            "email": f"{partes[0]}.{partes[1]}{i + 1}@example.com",
            "segmento": str(segmento[i]),
            "ciudad": ciudad[i],
            "region": str(region[i]),
            "fecha_alta": altas.iloc[i],
            "canal_captacion": str(rng.choice(CANALES_CAPTACION, p=[0.27, 0.30, 0.18, 0.17, 0.08])),
        })
    df = pd.DataFrame(filas)

    # Comportamiento oculto (no se exporta): intensidad de compra y abandono
    mult = df["segmento"].map({"Consumidor": 1.0, "Pequeña empresa": 1.7, "Corporativo": 2.6})
    df["intensidad"] = rng.gamma(0.75, 1.0, n) * mult
    vida = rng.exponential(620, n).astype(int) + 45
    base_vida = df["fecha_alta"].clip(lower=inicio)
    df["fecha_baja"] = base_vida + pd.to_timedelta(vida, unit="D")
    return df


def generar_ventas(rng: np.random.Generator, clientes: pd.DataFrame, productos: pd.DataFrame,
                   tiendas: pd.DataFrame) -> pd.DataFrame:
    fechas = pd.date_range(config.FECHA_INICIO, config.FECHA_FIN, freq="D")

    cli_ids = clientes["cliente_id"].to_numpy()
    cli_alta = clientes["fecha_alta"].to_numpy()
    cli_baja = clientes["fecha_baja"].to_numpy()
    cli_intensidad = clientes["intensidad"].to_numpy()
    cli_region = clientes["region"].to_numpy()
    cli_segmento = clientes["segmento"].to_numpy()

    # Probabilidad de producto precalculada por segmento
    prob_producto = {}
    for seg in SEGMENTOS:
        w = productos["peso"].to_numpy() * productos["categoria"].map(AFINIDAD[seg]).to_numpy()
        prob_producto[seg] = w / w.sum()

    prod_id = productos["producto_id"].to_numpy()
    prod_precio = productos["precio_lista"].to_numpy()
    prod_costo = productos["costo_estandar"].to_numpy()
    prod_cat = productos["categoria"].to_numpy()

    lineas = []
    pedido_num = 100000
    for fecha in fechas:
        anio, mes = fecha.year, fecha.month
        avance = (fecha - fechas[0]).days / (len(fechas) - 1)
        lam = PEDIDOS_BASE_DIA[anio] * ESTACIONALIDAD[mes] * EFECTO_DIA[fecha.dayofweek]
        semana_black = mes == 11 and 22 <= fecha.day <= 30
        if semana_black:
            lam *= 1.35
        n_pedidos = int(rng.poisson(lam))

        f64 = np.datetime64(fecha)
        activos = (cli_alta <= f64) & (cli_baja >= f64)
        idx_activos = np.flatnonzero(activos)
        w = cli_intensidad[idx_activos]
        elegidos = rng.choice(idx_activos, size=n_pedidos, p=w / w.sum())
        # los clientes que se dan de alta hoy hacen su primera compra hoy
        nuevos_hoy = np.flatnonzero(cli_alta == f64)
        elegidos = np.concatenate([nuevos_hoy, elegidos])

        abiertas = tiendas[tiendas["fecha_apertura"] <= fecha]
        fisicas = {}
        for region in REGIONES:
            t = abiertas[(abiertas["region"] == region) & (abiertas["canal"] == "Tienda física")]
            fisicas[region] = (t["tienda_id"].to_numpy(), (t["peso"] / t["peso"].sum()).to_numpy())
        online = dict(zip(*[abiertas[abiertas["canal"] == "Online"][c] for c in ("region", "tienda_id")]))

        prob_online = 0.22 + 0.17 * avance
        for c in elegidos:
            pedido_num += 1
            region, segmento = cli_region[c], cli_segmento[c]
            es_online = rng.random() < prob_online
            if es_online:
                tienda = online[region]
            else:
                ids, pesos = fisicas[region]
                tienda = rng.choice(ids, p=pesos)

            extra = {"Consumidor": 0.75, "Pequeña empresa": 1.15, "Corporativo": 1.65}[segmento]
            n_lineas = min(1 + int(rng.poisson(extra)), 6)
            seleccion = rng.choice(len(prod_id), size=n_lineas, replace=False, p=prob_producto[segmento])

            for p in seleccion:
                precio = round(float(prod_precio[p]) * AJUSTE_PRECIO[anio], 2)
                tabla_costo = AJUSTE_COSTO_TECNOLOGIA if prod_cat[p] == "Tecnología" else AJUSTE_COSTO
                costo = round(float(prod_costo[p]) * tabla_costo[anio], 2)

                # Unidades: más en artículos baratos y en clientes empresariales
                media_extra = 1.1 if precio < 30 else (0.45 if precio < 150 else 0.12)
                media_extra *= {"Consumidor": 0.8, "Pequeña empresa": 1.4, "Corporativo": 2.2}[segmento]
                cantidad = 1 + int(rng.poisson(media_extra))

                # Política de descuentos: campañas, canal y segmento
                probs = np.array([0.60, 0.15, 0.13, 0.07, 0.035, 0.015])
                if mes == 11 or mes == 7:
                    probs = np.array([0.38, 0.14, 0.20, 0.13, 0.10, 0.05])
                if semana_black:
                    probs = np.array([0.18, 0.08, 0.20, 0.22, 0.20, 0.12])
                if segmento == "Corporativo":
                    probs = probs * np.array([0.65, 0.9, 1.6, 1.7, 1.2, 1.0])
                if es_online:
                    probs = probs * np.array([0.88, 1.1, 1.15, 1.15, 1.2, 1.2])
                descuento = float(rng.choice(NIVELES_DESCUENTO, p=probs / probs.sum()))

                lineas.append((pedido_num, fecha, cli_ids[c], prod_id[p], tienda, cantidad,
                               precio, descuento, costo))

    ventas = pd.DataFrame(lineas, columns=[
        "pedido_id", "fecha", "cliente_id", "producto_id", "tienda_id",
        "cantidad", "precio_unitario", "descuento_pct", "costo_unitario"])
    ventas["pedido_id"] = "PED-" + ventas["pedido_id"].astype(str)
    ventas.insert(0, "venta_id", np.arange(1, len(ventas) + 1))
    return ventas


def generar_verdad(semilla: int = config.SEMILLA) -> dict[str, pd.DataFrame]:
    """Devuelve las tablas sin errores. Determinista para una misma semilla."""
    rng = np.random.default_rng(semilla)
    tiendas = generar_tiendas()
    productos = generar_productos(rng)
    clientes = generar_clientes(rng)
    ventas = generar_ventas(rng, clientes, productos, tiendas)
    # Solo se conservan clientes con al menos una compra o dados de alta en el periodo
    return {"tiendas": tiendas, "productos": productos, "clientes": clientes, "ventas": ventas}


# ---------------------------------------------------------------------------
# 2. Inyección de problemas de calidad
# ---------------------------------------------------------------------------
def _muestra(rng: np.random.Generator, n: int, proporcion: float) -> np.ndarray:
    """Índices aleatorios (sin repetición) que cubren `proporcion` de n filas."""
    return rng.choice(n, size=max(1, int(n * proporcion)), replace=False)


def _fecha_mixta(rng: np.random.Generator, fechas: pd.Series) -> pd.Series:
    """Mezcla tres formatos no ambiguos: ISO, día/mes/año y año/mes/día."""
    salida = fechas.dt.strftime("%Y-%m-%d").astype(object)
    azar = rng.random(len(fechas))
    salida[azar < 0.22] = fechas[azar < 0.22].dt.strftime("%d/%m/%Y")
    salida[azar > 0.93] = fechas[azar > 0.93].dt.strftime("%Y/%m/%d")
    return salida


def _dinero_sucio(rng: np.random.Generator, valores: pd.Series, proporcion: float) -> pd.Series:
    """Algunos importes llegan como '$1,234.50' o con coma decimal '1234,50'."""
    salida = valores.map(lambda v: f"{v:.2f}").astype(object)
    azar = rng.random(len(valores))
    con_simbolo = azar < proporcion / 2
    con_coma = (azar >= proporcion / 2) & (azar < proporcion)
    salida[con_simbolo] = valores[con_simbolo].map(lambda v: f"${v:,.2f}")
    salida[con_coma] = valores[con_coma].map(lambda v: f"{v:.2f}".replace(".", ","))
    return salida


def _texto_sucio(rng: np.random.Generator, serie: pd.Series, proporcion: float) -> pd.Series:
    """Mayúsculas, minúsculas y espacios sobrantes."""
    salida = serie.astype(object).copy()
    for i in _muestra(rng, len(serie), proporcion):
        valor = str(salida.iat[i])
        variante = rng.integers(0, 4)
        salida.iat[i] = [valor.upper(), valor.lower(), f"  {valor} ", valor.replace(" ", "  ")][variante]
    return salida


def _ensuciar_clientes(rng: np.random.Generator, clientes: pd.DataFrame) -> pd.DataFrame:
    df = clientes.drop(columns=["intensidad", "fecha_baja"]).copy()
    df["fecha_alta"] = _fecha_mixta(rng, df["fecha_alta"])
    df["nombre"] = _texto_sucio(rng, df["nombre"], 0.12)
    df["email"] = _texto_sucio(rng, df["email"], 0.06)
    df.loc[_muestra(rng, len(df), 0.03), "email"] = ""
    variantes_seg = {
        "Consumidor": ["consumidor", "CONSUMIDOR", "Consumidor final", " Consumidor "],
        "Pequeña empresa": ["pequeña empresa", "Pequena Empresa", "PYME", "Pyme "],
        "Corporativo": ["corporativo", "CORPORATIVO", "Corp.", " Corporativo"],
    }
    for i in _muestra(rng, len(df), 0.10):
        df.at[i, "segmento"] = str(rng.choice(variantes_seg[clientes.at[i, "segmento"]]))
    df["region"] = _texto_sucio(rng, df["region"], 0.07)
    df["ciudad"] = _texto_sucio(rng, df["ciudad"], 0.07)
    df.loc[_muestra(rng, len(df), 0.025), "canal_captacion"] = ""

    # Duplicados: la copia aparece después del registro original
    copias = df.iloc[_muestra(rng, len(df), 0.015)].copy()
    copias["nombre"] = copias["nombre"].str.upper()
    return pd.concat([df, copias], ignore_index=True).rename(columns={"cliente_id": "id_cliente"})


def _ensuciar_productos(rng: np.random.Generator, productos: pd.DataFrame) -> pd.DataFrame:
    df = productos.drop(columns=["peso"]).copy()
    df["precio_lista"] = _dinero_sucio(rng, df["precio_lista"], 0.20)
    df["costo_estandar"] = _dinero_sucio(rng, df["costo_estandar"], 0.15)
    for i in _muestra(rng, len(df), 0.18):
        cat = productos.at[i, "categoria"]
        df.at[i, "categoria"] = [cat.upper(), cat.lower(), _sin_acentos(cat), f" {cat}  "][rng.integers(0, 4)]
    df["nombre"] = _texto_sucio_espacios(rng, df["nombre"], 0.10)
    df.loc[_muestra(rng, len(df), 0.05), "marca"] = ""  # recuperable desde el nombre
    copias = df.iloc[_muestra(rng, len(df), 0.03)]
    return pd.concat([df, copias], ignore_index=True).rename(columns={"producto_id": "id_producto"})


def _texto_sucio_espacios(rng: np.random.Generator, serie: pd.Series, proporcion: float) -> pd.Series:
    """Solo espacios sobrantes (no altera mayúsculas de códigos de modelo)."""
    salida = serie.astype(object).copy()
    for i in _muestra(rng, len(serie), proporcion):
        salida.iat[i] = f"  {salida.iat[i]}  ".replace(" ", "  ", 1)
    return salida


def _ensuciar_tiendas(rng: np.random.Generator, tiendas: pd.DataFrame) -> pd.DataFrame:
    df = tiendas.drop(columns=["peso"]).copy()
    df["fecha_apertura"] = _fecha_mixta(rng, df["fecha_apertura"])
    df["region"] = _texto_sucio(rng, df["region"], 0.30)
    df["canal"] = df["canal"].astype(object)
    variantes = {"Online": ["ONLINE", "on-line", " Online "],
                 "Tienda física": ["tienda fisica", "TIENDA FÍSICA", "Tienda Fisica "]}
    for i in _muestra(rng, len(df), 0.35):
        df.at[i, "canal"] = str(rng.choice(variantes[tiendas.at[i, "canal"]]))
    return df.rename(columns={"tienda_id": "id_tienda"})


def _ensuciar_ventas(rng: np.random.Generator, ventas: pd.DataFrame) -> pd.DataFrame:
    n = len(ventas)
    df = ventas.copy().astype({"cantidad": object})
    df["fecha"] = _fecha_mixta(rng, ventas["fecha"])
    df["precio_unitario"] = _dinero_sucio(rng, ventas["precio_unitario"], 0.07)
    df["costo_unitario"] = _dinero_sucio(rng, ventas["costo_unitario"], 0.04)

    # Descuento en tres formatos; vacío significa "sin descuento"
    desc = ventas["descuento_pct"].map(lambda v: f"{v:.2f}").astype(object)
    azar = rng.random(n)
    desc[azar < 0.06] = ventas.loc[azar < 0.06, "descuento_pct"].map(lambda v: f"{v * 100:.0f}%")
    en_entero = (azar >= 0.06) & (azar < 0.09) & (ventas["descuento_pct"] > 0).to_numpy()
    desc[en_entero] = ventas.loc[en_entero, "descuento_pct"].map(lambda v: f"{v * 100:.0f}")
    vacios = (azar > 0.96) & (ventas["descuento_pct"] == 0).to_numpy()
    desc[vacios] = ""
    df["descuento_pct"] = desc

    for col, prop in (("cliente_id", 0.03), ("producto_id", 0.02), ("tienda_id", 0.02)):
        idx = _muestra(rng, n, prop)
        df.loc[idx, col] = [f" {v.lower()} " for v in df.loc[idx, col]]
    idx = _muestra(rng, n, 0.02)
    df.loc[idx, "cantidad"] = [f"{int(v)}.0" for v in df.loc[idx, "cantidad"]]
    df.loc[_muestra(rng, n, 0.006), "costo_unitario"] = ""  # imputable

    # --- Filas basura: registros NUEVOS que el ETL debe rechazar --------------
    problemas = ["cantidad_negativa", "cantidad_cero", "cliente_inexistente", "producto_inexistente",
                 "fecha_invalida", "fecha_fuera_de_rango", "precio_atipico", "fecha_vacia"]
    cupos = [150, 60, 110, 70, 50, 60, 55, 35]
    basura = []
    siguiente_id = int(ventas["venta_id"].max()) + 1
    for problema, cupo in zip(problemas, cupos):
        base = df.iloc[rng.choice(n, cupo, replace=False)].copy()
        base["venta_id"] = np.arange(siguiente_id, siguiente_id + cupo)
        siguiente_id += cupo
        real = ventas.loc[base.index]
        base["fecha"] = real["fecha"].dt.strftime("%Y-%m-%d")
        if problema == "cantidad_negativa":
            base["cantidad"] = -real["cantidad"]
        elif problema == "cantidad_cero":
            base["cantidad"] = 0
        elif problema == "cliente_inexistente":
            base["cliente_id"] = [f"C9{v:04d}" for v in rng.integers(0, 9999, cupo)]
        elif problema == "producto_inexistente":
            base["producto_id"] = [f"P9{v:03d}" for v in rng.integers(0, 999, cupo)]
        elif problema == "fecha_invalida":
            base["fecha"] = [str(rng.choice(["2024-13-05", "31/02/2025", "sin fecha", "2023-00-10"]))
                             for _ in range(cupo)]
        elif problema == "fecha_fuera_de_rango":
            base["fecha"] = [str(rng.choice(["2019-05-14", "2031-01-20", "1900-01-01"])) for _ in range(cupo)]
        elif problema == "precio_atipico":
            base["precio_unitario"] = (real["precio_unitario"] * 100).map(lambda v: f"{v:.2f}")
        elif problema == "fecha_vacia":
            base["fecha"] = ""
        base["_anio_archivo"] = real["fecha"].dt.year
        basura.append(base)

    df["_anio_archivo"] = ventas["fecha"].dt.year
    duplicados = df.iloc[_muestra(rng, n, 0.009)]
    todo = pd.concat([df, duplicados, *basura], ignore_index=True)
    todo = todo.iloc[rng.permutation(len(todo))].sort_values("_anio_archivo", kind="stable")
    return todo.rename(columns={"venta_id": "id_linea", "pedido_id": "id_pedido", "cliente_id": "id_cliente",
                                "producto_id": "id_producto", "tienda_id": "id_tienda",
                                "descuento_pct": "descuento"})


def ensuciar(verdad: dict[str, pd.DataFrame], semilla: int = config.SEMILLA) -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(semilla + 1)
    salida = {
        "clientes_raw": _ensuciar_clientes(rng, verdad["clientes"]),
        "productos_raw": _ensuciar_productos(rng, verdad["productos"]),
        "tiendas_raw": _ensuciar_tiendas(rng, verdad["tiendas"]),
    }
    ventas = _ensuciar_ventas(rng, verdad["ventas"])
    for anio, grupo in ventas.groupby("_anio_archivo"):
        salida[f"ventas_raw_{anio}"] = grupo.drop(columns="_anio_archivo")
    return salida


def main() -> None:
    config.preparar_consola()
    config.DATA_RAW.mkdir(parents=True, exist_ok=True)
    verdad = generar_verdad()
    for nombre, tabla in ensuciar(verdad).items():
        ruta = config.DATA_RAW / f"{nombre}.csv"
        tabla.to_csv(ruta, index=False, encoding="utf-8", lineterminator="\n")
        print(f"  {ruta.relative_to(config.ROOT).as_posix():38s} {len(tabla):>7,} filas")


if __name__ == "__main__":
    main()

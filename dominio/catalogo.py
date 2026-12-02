"""Catálogo del CePSO: árbol de aptitud, habilitaciones que informa y vigencias.

El árbol tiene dos ramas que convergen en un tronco común, de mayor a menor
exigencia psicofísica:

    ATJ2 -> ATJ1 -> ATO ┐
                        ├-> PT15 -> BT2 -> BT1 -> ATA -> MTA -> Izaje
    MTJ2 -> MTJ1 -> MTO ┘

Reglas de propagación:

* El verde (apto) propaga hacia abajo: si es apto para ATO, lo es para PT15,
  BT2, BT1, ATA, MTA e Izaje.
* El rojo (no apto) propaga hacia arriba: si no es apto para ATO, tampoco para
  ATJ1 ni ATJ2.
* Lo que no queda alcanzado por ninguna propagación es indeterminado: si mañana
  se pide esa habilitación, hay que evaluar de nuevo.

Sólo se guardan las marcas explícitas; el resto se recalcula. Un verde arriba de
un rojo es contradictorio y la aplicación lo impide.
"""
import calendar
from datetime import date

# códigos del árbol -> datos del nodo
NODOS = {
    "atj2": {"nombre": "ATJ2", "detalle": "Jefe de trabajo AT · 2 cuadrillas",
             "roles": ["ATJ2"]},
    "atj1": {"nombre": "ATJ1", "detalle": "Jefe de trabajo AT · 1 cuadrilla",
             "roles": ["ATJ1"]},
    "ato": {"nombre": "ATO", "detalle": "Operario de AT", "roles": ["ATO"]},
    "mtj2": {"nombre": "MTJ2", "detalle": "Jefe de trabajo MT · 2 cuadrillas",
             "roles": ["MTJ2"]},
    "mtj1": {"nombre": "MTJ1", "detalle": "Jefe de trabajo MT · 1 cuadrilla",
             "roles": ["MTJ1"]},
    "mto": {"nombre": "MTO", "detalle": "Operario de MT", "roles": ["MTO"]},
    "pt15": {"nombre": "PT15", "detalle": "Trabajos en la vía · Sala y EOR",
             "roles": []},
    "bt2": {"nombre": "BT2", "detalle": "Jefe de trabajo BT", "roles": ["BT2"]},
    "bt1": {"nombre": "BT1", "detalle": "Operario de BT", "roles": ["BT1"]},
    "ata": {"nombre": "ATA", "detalle": "Auxiliar de AT", "roles": ["ATA"]},
    "mta": {"nombre": "MTA", "detalle": "Auxiliar de MT", "roles": ["MTA"]},
    "izaje": {"nombre": "Izaje + Minicargador", "detalle": "Izaje, elevación y maquinaria",
              "roles": []},
}

# padres de cada nodo (el árbol converge: PT15 tiene dos)
PADRES = {
    "atj2": [], "atj1": ["atj2"], "ato": ["atj1"],
    "mtj2": [], "mtj1": ["mtj2"], "mto": ["mtj1"],
    "pt15": ["ato", "mto"],
    "bt2": ["pt15"], "bt1": ["bt2"], "ata": ["bt1"], "mta": ["ata"],
    "izaje": ["mta"],
}

# orden de dibujo: filas del árbol, con la rama izquierda y la derecha
FILAS = [("atj2", "mtj2"), ("atj1", "mtj1"), ("ato", "mto"),
         ("pt15", None), ("bt2", None), ("bt1", None), ("ata", None),
         ("mta", None), ("izaje", None)]

# Habilitaciones que se informan en el certificado. La clave es la unidad que
# se solicita y se filtra; en los nodos con rol, la clave es el propio nodo
# (así el certificado dice «Alta Tensión · ATO» y no una habilitación genérica).
# (clave, nombre en el certificado, rol que se agrega al nombre)
INFORMADAS = {
    "atj2": [("atj2", "Trabajos con Tensión en Alta Tensión", "ATJ2")],
    "atj1": [("atj1", "Trabajos con Tensión en Alta Tensión", "ATJ1")],
    "ato": [("ato", "Trabajos con Tensión en Alta Tensión", "ATO")],
    "ata": [("ata", "Trabajos con Tensión en Alta Tensión", "ATA")],
    "mtj2": [("mtj2", "Trabajos con Tensión en Media Tensión", "MTJ2")],
    "mtj1": [("mtj1", "Trabajos con Tensión en Media Tensión", "MTJ1")],
    "mto": [("mto", "Trabajos con Tensión en Media Tensión", "MTO")],
    "mta": [("mta", "Trabajos con Tensión en Media Tensión", "MTA")],
    "bt2": [("bt2", "Trabajos con Tensión en Baja Tensión", "BT2")],
    "bt1": [("bt1", "Trabajos con Tensión en Baja Tensión", "BT1")],
    "pt15": [("sala", "PT15 · Operador de Sala", ""),
             ("eor", "PT15 · Encargado de Operación de Retén", "")],
    "izaje": [("grua", "Operador de Grúa", ""),
              ("hidro", "Operador de Hidroelevador", ""),
              ("puente_grua", "Operación de Puente Grúa", ""),
              ("autoelevador", "Operación de Autoelevador", ""),
              ("minicargador", "Operación de Minicargador", ""),
              ("gran_porte", "Operación de Grúa de Gran Porte", "")],
}

# Agrupaciones para el filtro del historial: se filtra por habilitación, no por
# rol. Las de tensión incluyen todos sus roles.
GRUPOS_FILTRO = [
    ("Trabajos con Tensión en Alta Tensión", ["atj2", "atj1", "ato", "ata"]),
    ("Trabajos con Tensión en Media Tensión", ["mtj2", "mtj1", "mto", "mta"]),
    ("Trabajos con Tensión en Baja Tensión", ["bt2", "bt1"]),
    ("PT15 · Operador de Sala", ["sala"]),
    ("PT15 · Encargado de Operación de Retén", ["eor"]),
    ("Operador de Grúa", ["grua"]),
    ("Operador de Hidroelevador", ["hidro"]),
    ("Operación de Puente Grúa", ["puente_grua"]),
    ("Operación de Autoelevador", ["autoelevador"]),
    ("Operación de Minicargador", ["minicargador"]),
    ("Operación de Grúa de Gran Porte", ["gran_porte"]),
]

# vigencia de la aptitud psicológica, en meses (a confirmar con Desarrollo Humano)
VIGENCIA_MESES = {"atj2": 24, "atj1": 24, "ato": 24, "ata": 24,
                  "mtj2": 24, "mtj1": 24, "mto": 24, "mta": 24,
                  "bt2": 24, "bt1": 24,
                  "sala": 36, "eor": 36,
                  "grua": 12, "hidro": 12, "puente_grua": 12,
                  "autoelevador": 12, "minicargador": 12, "gran_porte": 12}

ESTADOS_NODO = {"A": "Apto", "NA": "No apto"}


# ------------------------------------------------------------------ árbol
def ancestros(nodo):
    """Nodos más exigentes que dependen de éste (hacia arriba)."""
    vistos, pila = set(), list(PADRES.get(nodo, []))
    while pila:
        n = pila.pop()
        if n in vistos:
            continue
        vistos.add(n)
        pila.extend(PADRES.get(n, []))
    return vistos


def descendientes(nodo):
    """Nodos menos exigentes que éste (hacia abajo)."""
    hijos = {n: [h for h, ps in PADRES.items() if n in ps] for n in NODOS}
    vistos, pila = set(), list(hijos.get(nodo, []))
    while pila:
        n = pila.pop()
        if n in vistos:
            continue
        vistos.add(n)
        pila.extend(hijos.get(n, []))
    return vistos


def estado_nodos(marcas):
    """Estado efectivo de cada nodo a partir de las marcas explícitas.

    Devuelve {nodo: {"letra": "A"|"NA"|"", "origen": nodo que lo propaga}}.
    """
    resultado = {}
    for nodo in NODOS:
        verde = next((n for n in [nodo] + list(ancestros(nodo))
                      if marcas.get(n) == "A"), None)
        rojo = next((n for n in [nodo] + list(descendientes(nodo))
                     if marcas.get(n) == "NA"), None)
        if verde and rojo:
            # contradicción: no debería llegar acá (se impide al marcar)
            resultado[nodo] = {"letra": "NA", "origen": rojo, "conflicto": True}
        elif verde:
            resultado[nodo] = {"letra": "A", "origen": verde}
        elif rojo:
            resultado[nodo] = {"letra": "NA", "origen": rojo}
        else:
            resultado[nodo] = {"letra": "", "origen": None}
    return resultado


def conflicto(marcas):
    """True si hay un verde arriba de un rojo (estado imposible)."""
    for nodo in NODOS:
        for abajo in descendientes(nodo):
            if marcas.get(nodo) == "A" and marcas.get(abajo) == "NA":
                return (nodo, abajo)
    return None


# ------------------------------------------------------- habilitaciones
def informadas_de(nodo):
    return INFORMADAS.get(nodo, [])


def nodo_de_habilitacion(clave):
    for nodo, items in INFORMADAS.items():
        if any(i[0] == clave for i in items):
            return nodo
    return None


def nombre_certificado(clave):
    for items in INFORMADAS.values():
        for k, nombre, rol in items:
            if k == clave:
                return f"{nombre} · {rol}" if rol else nombre
    return clave


NOMBRE_CORTO = {
    "atj2": "AT · ATJ2", "atj1": "AT · ATJ1", "ato": "AT · ATO",
    "ata": "AT · ATA", "mtj2": "MT · MTJ2", "mtj1": "MT · MTJ1",
    "mto": "MT · MTO", "mta": "MT · MTA", "bt2": "BT · BT2",
    "bt1": "BT · BT1", "sala": "PT15 Sala", "eor": "PT15 EOR",
    "grua": "Grúa", "hidro": "Hidroelevador", "puente_grua": "Puente grúa",
    "autoelevador": "Autoelevador", "minicargador": "Minicargador",
    "gran_porte": "Grúa gran porte",
}


# orden en que se informan las habilitaciones (el del árbol)
ORDEN_CLAVES = [clave for fila in FILAS for nodo in fila if nodo
                for clave, _n, _r in INFORMADAS[nodo]]


def orden_de(clave):
    try:
        return ORDEN_CLAVES.index(clave)
    except ValueError:
        return 99


def nombre_corto(clave):
    return NOMBRE_CORTO.get(clave, clave)


def claves_del_grupo(etiqueta):
    for nombre, claves in GRUPOS_FILTRO:
        if nombre == etiqueta:
            return claves
    return []


def vencimiento(desde, meses):
    """Fecha de vencimiento a partir de una fecha y una cantidad de meses."""
    if not desde or not meses:
        return ""
    anio, mes = desde.year, desde.month + meses
    anio += (mes - 1) // 12
    mes = (mes - 1) % 12 + 1
    dia = min(desde.day, calendar.monthrange(anio, mes)[1])
    return date(anio, mes, dia)


def tiene_seguimiento(items):
    """La indicación de seguimiento existe en el catálogo del CePSO."""
    return "seguimiento" in items

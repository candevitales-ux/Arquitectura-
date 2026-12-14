"""Modelo de la vivienda y de su estructura.

Coordenadas en metros, sobre ejes estructurales:
  x = profundidad (0 = frente / línea de edificación, 15 = contrafrente)
  y = ancho del lote (0 = medianera inferior, 10 = medianera superior)
En los dibujos la calle queda a la IZQUIERDA.
"""

# ---------------------------------------------------------------- ejes
EJES_X = {"1": 0.0, "2": 3.8, "3": 6.4, "4": 9.0, "5": 15.0}
EJES_Y = {"A": 0.0, "B": 3.2, "C": 6.6, "D": 10.0}

# ---------------------------------------------------------------- columnas
# Numeradas de izquierda a derecha y de arriba hacia abajo (fila D -> fila A)
COLUMNAS = {}
_n = 1
for ey in ["D", "C", "B", "A"]:
    for ex in ["1", "2", "3", "4", "5"]:
        COLUMNAS[f"C{_n}"] = dict(x=EJES_X[ex], y=EJES_Y[ey], b=0.20, d=0.20, eje=f"{ex}-{ey}")
        _n += 1
# columnas de la fachada de doble altura y la de la cocina: un poco mayores
for c in ["C9", "C10", "C15"]:
    COLUMNAS[c]["b"] = COLUMNAS[c]["d"] = 0.25

# ---------------------------------------------------------------- vigas
# tipo: normal | invertida | brochal | borde
def V(x1, y1, x2, y2, b, h, tipo="normal", apoyos="", nota="", lt=0.5, lado=1):
    return dict(x1=x1, y1=y1, x2=x2, y2=y2, b=b, h=h, tipo=tipo, apoyos=apoyos, nota=nota, lt=lt, lado=lado)

VIGAS_E = {  # entrepiso (losa sobre planta baja)
    "V1": V(0, 10, 15, 10, .20, .40, apoyos="C1-C2-C3-C4-C5", nota="Medianera. Tramo 4-5 (6,00 m) h=0,55 con losa baja", lt=.18),
    "V2": V(0, 6.6, 9, 6.6, .20, .40, apoyos="C6-C7-C8-C9", nota="Eje C. Borde de escalera", lt=.2),
    "V3": V(9, 6.6, 15, 6.6, .20, .55, "invertida", "C9-C10", "INVERTIDA (losa baja). Borde de doble altura: sobresale y forma el zócalo de la baranda", lt=.72),
    "V4": V(3.8, 4.8, 6.4, 4.8, .15, .30, "brochal", "V8-V9", "Viga brochal apoyada en vigas (pleno / baño)", lt=.3),
    "V5": V(0, 3.2, 15, 3.2, .20, .40, apoyos="C11-C12-C13-C14-C15", nota="Eje B. Tramo 4-5 h=0,55", lt=.18),
    "V6": V(0, 0, 15, 0, .20, .40, apoyos="C16-C17-C18-C19-C20", nota="Medianera. Tramo 4-5 h=0,55", lt=.18),
    "V7": V(0, 0, 0, 10, .20, .40, apoyos="C16-C11-C6-C1", nota="Frente. Recibe el balcón LV1", lt=.82, lado=-1),
    "V8": V(3.8, 0, 3.8, 10, .20, .40, apoyos="C17-C12-C7-C2", nota="Tramo A-B agregado sobre la cochera para empotrar el balcón", lt=.25, lado=-1),
    "V9": V(6.4, 0, 6.4, 10, .20, .40, apoyos="C18-C13-C8-C3", nota="Bordes de patio y escalera", lt=.82, lado=-1),
    "V10": V(9, 0, 9, 10, .20, .40, apoyos="C19-C14-C9-C4", nota="Empotra la pasarela LV2", lt=.62, lado=-1),
    "V11": V(11.6, 6.6, 11.6, 10, .20, .40, "invertida", "V3-V1", "INVERTIDA enrasada con el piso. Viga sobre viga (apoya en V3 y V1)", lt=.5, lado=1),
    "V12": V(15, 0, 15, 3.2, .20, .40, apoyos="C20-C15", nota="Contrafrente galería", lt=.5, lado=1),
    "V13": V(15, 6.6, 15, 10, .20, .40, apoyos="C10-C5", nota="Contrafrente, losa baja. Recibe balcón LV3", lt=.5, lado=1),
}

VIGAS_T = {  # techo (losa sobre primer piso)
    "VT1": V(0, 10, 15, 10, .20, .40, apoyos="C1-C2-C3-C4-C5", nota="Medianera. Tramo 4-5 h=0,50", lt=.18),
    "VT2": V(0, 6.6, 15, 6.6, .20, .40, apoyos="C6-C7-C8-C9-C10", nota="Eje C. Tramo 4-5 h=0,50", lt=.18),
    "VT3": V(3.8, 4.8, 6.4, 4.8, .15, .30, "brochal", "VT7-VT8", "Viga brochal (pleno + lucarna baño 1)", lt=.3),
    "VT4": V(0, 3.2, 15, 3.2, .20, .40, apoyos="C11-C12-C13-C14-C15", nota="Eje B. Tramo 4-5 h=0,50", lt=.18),
    "VT5": V(0, 0, 15, 0, .20, .40, apoyos="C16-C17-C18-C19-C20", nota="Medianera. Tramo 4-5 h=0,50", lt=.18),
    "VT6": V(0, 0, 0, 10, .20, .40, apoyos="C16-C11-C6-C1", nota="Frente", lt=.82, lado=-1),
    "VT7": V(3.8, 3.2, 3.8, 10, .20, .40, apoyos="C12-C7-C2", nota="Sin tramo A-B: LT9 es unidireccional", lt=.75, lado=-1),
    "VT8": V(6.4, 0, 6.4, 10, .20, .40, apoyos="C18-C13-C8-C3", nota="Bordes de patio y tragaluz", lt=.82, lado=-1),
    "VT9": V(9, 0, 9, 10, .20, .40, apoyos="C19-C14-C9-C4", nota="", lt=.62, lado=-1),
    "VT10": V(15, 0, 15, 10, .20, .40, apoyos="C20-C15-C10-C5", nota="Contrafrente. Dintel del ventanal de doble altura", lt=.5, lado=1),
}

# ---------------------------------------------------------------- losas
def L(x0, y0, x1, y1, tipo, h, dir=None, lb=False, apoyos="", nota="", huecos=None):
    return dict(r=(x0, y0, x1, y1), tipo=tipo, h=h, dir=dir, lb=lb, apoyos=apoyos, nota=nota, huecos=huecos or [])

PLENO = (5.8, 4.8, 6.4, 5.4)
LUCARNA1 = (4.6, 3.6, 5.4, 4.4)
LUCARNA2 = (9.8, 8.4, 10.6, 9.2)

LOSAS_E = {
    "L1": L(0, 6.6, 3.8, 10, "cruzada", .12, apoyos="V1-V2-V7-V8"),
    "L2": L(6.4, 6.6, 9, 10, "cruzada", .12, apoyos="V1-V2-V9-V10"),
    "L3": L(9, 6.6, 11.6, 10, "cruzada", .12, lb=True, apoyos="V1-V3-V10-V11", nota="Losa baja: el relleno aloja los desagües del baño 2"),
    "L4": L(11.6, 6.6, 15, 10, "cruzada", .12, lb=True, apoyos="V1-V3-V11-V13", nota="Losa baja"),
    "L5": L(0, 3.2, 3.8, 6.6, "cruzada", .12, apoyos="V2-V5-V7-V8"),
    "L6": L(3.8, 4.8, 6.4, 6.6, "cruzada", .10, apoyos="V2-V4-V8-V9", nota="Hueco de pleno con barras de refuerzo", huecos=[PLENO]),
    "L7": L(3.8, 3.2, 6.4, 4.8, "cruzada", .10, apoyos="V4-V5-V8-V9"),
    "L8": L(6.4, 3.2, 9, 6.6, "cruzada", .12, apoyos="V2-V5-V9-V10", nota="Contrapesa la pasarela LV2"),
    "L9": L(0, 0, 3.8, 3.2, "cruzada", .12, apoyos="V5-V6-V7-V8"),
    "L10": L(3.8, 0, 6.4, 3.2, "cruzada", .10, apoyos="V5-V6-V8-V9"),
    "L11": L(9, 0, 15, 3.2, "cruzada", .12, apoyos="V5-V6-V10-V12", nota="6,00/3,20 = 1,88 < 2"),
    "LV1": L(-1.2, 0, 0, 6.6, "voladizo", .12, dir="-x", apoyos="V7 (empotrada en L9 y L5)", nota="Balcón frontal"),
    "LV2": L(9, 3.2, 10.2, 6.6, "voladizo", .12, dir="+x", apoyos="V10 (empotrada en L8)", nota="Pasarela sobre la doble altura"),
    "LV3": L(15, 6.6, 16.5, 10, "voladizo", .15, dir="+x", lb=True, apoyos="V13 (empotrada en L4)", nota="Balcón trasero, losa baja"),
}

LOSAS_T = {
    "LT1": L(0, 6.6, 3.8, 10, "cruzada", .10, apoyos="VT1-VT2-VT6-VT7"),
    "LT2": L(6.4, 6.6, 9, 10, "cruzada", .10, apoyos="VT1-VT2-VT8-VT9"),
    "LT3": L(9, 6.6, 15, 10, "cruzada", .12, apoyos="VT1-VT2-VT9-VT10", nota="Lucarna baño 2 con refuerzo", huecos=[LUCARNA2]),
    "LT4": L(0, 3.2, 3.8, 6.6, "cruzada", .10, apoyos="VT2-VT4-VT6-VT7"),
    "LT5": L(3.8, 4.8, 6.4, 6.6, "cruzada", .10, apoyos="VT2-VT3-VT7-VT8", nota="Salida del pleno", huecos=[PLENO]),
    "LT6": L(3.8, 3.2, 6.4, 4.8, "cruzada", .10, apoyos="VT3-VT4-VT7-VT8", nota="Lucarna baño 1", huecos=[LUCARNA1]),
    "LT7": L(6.4, 3.2, 9, 6.6, "cruzada", .10, apoyos="VT2-VT4-VT8-VT9"),
    "LT8": L(9, 3.2, 15, 6.6, "cruzada", .12, apoyos="VT2-VT4-VT9-VT10", nota="Cubre doble altura y pasarela"),
    "LT9": L(0, 0, 6.4, 3.2, "uni", .12, dir="y", apoyos="VT4-VT5", nota="6,40/3,20 = 2,0 -> unidireccional"),
    "LT10": L(9, 0, 15, 3.2, "cruzada", .12, apoyos="VT4-VT5-VT9-VT10"),
    "LTV1": L(15, 0, 15.8, 3.2, "voladizo", .10, dir="+x", apoyos="VT10 (empotrada en LT10)", nota="Alero"),
}
LOSAS_T["LTV1"]["lab"] = (16.45, 1.6)
LOSAS_E["LV1"]["lab"] = (-2.05, 3.3)
LOSAS_E["LV2"]["lab"] = (11.0, 5.75)
LOSAS_E["LV3"]["lab"] = (16.5, 11.15)

HUECOS_E = {
    "escalera": (3.8, 6.6, 6.4, 10),
    "patio": (6.4, 0, 9, 3.2),
    "doble altura": (10.2, 3.2, 15, 6.6),
}
HUECOS_T = {
    "tragaluz": (3.8, 6.6, 6.4, 10),
    "patio": (6.4, 0, 9, 3.2),
}

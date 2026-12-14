"""Planta arquitectónica: muros, aberturas, locales, escaleras y cotas."""
import math
import matplotlib.patches as mp
from matplotlib.patches import Rectangle, Arc, Polygon

EXT = 0.30   # muro exterior / medianera
INT = 0.15   # tabique interior
PAT = 0.20   # muro de patio

GRIS_MURO = "#3a3a3a"
VERDE = "#cfe8c3"

# Muro: (x1,y1,x2,y2,espesor,[(a,b,tipo,lado)])  a,b = coordenada a lo largo del muro
# tipo: 'v' ventana, 'p' puerta, 'pv' puerta-ventana, 'po' portón, 'a' vano libre, 'vd' ventanal doble altura
MUROS_PB = [
    (0, 0, 15, 0, EXT, []),                                    # medianera inferior
    (0, 10, 15, 10, EXT, []),                                  # medianera superior
    (0, 0, 0, 10, EXT, [(0.35, 2.85, "po", 1), (4.4, 5.4, "p", 1), (7.4, 9.2, "v", 1)]),   # frente
    (15, 3.2, 15, 10, EXT, [(3.45, 6.35, "vd", 1), (6.85, 9.7, "v", 1)]),                # contrafrente living
    (0, 3.2, 6.4, 3.2, INT, [(1.8, 2.6, "p", 1)]),             # cochera / hall
    (6.4, 3.2, 9, 3.2, PAT, [(6.7, 8.7, "v", 1)]),             # patio / cocina
    (9, 3.2, 15, 3.2, PAT, [(9.5, 14.5, "pv", 1)]),            # galería / living
    (3.8, 3.2, 3.8, 4.8, INT, []),                             # toilette
    (3.8, 4.8, 6.4, 4.8, INT, [(4.15, 4.85, "p", 1)]),         # toilette / pasillo
    (0, 6.6, 3.8, 6.6, INT, [(2.6, 3.4, "p", -1)]),            # hall / dormitorio PB
    (3.8, 6.6, 3.8, 10, INT, []),                              # dormitorio / escalera
    (6.4, 6.6, 6.4, 10, INT, []),                              # escalera / cocina
    (6.4, 0, 6.4, 3.2, PAT, []),                               # cochera / patio
    (9, 6.6, 9, 7.8, INT, []),                                 # tabique cocina con C9
]

MUROS_1P = [
    (0, 0, 15, 0, EXT, []),
    (0, 10, 15, 10, EXT, []),
    (0, 0, 0, 10, EXT, [(0.6, 2.6, "pv", 1), (3.9, 5.9, "pv", 1), (7.4, 9.2, "v", 1)]),
    (15, 0, 15, 3.2, EXT, [(0.6, 2.6, "v", 1)]),
    (15, 3.2, 15, 6.6, EXT, [(3.35, 6.45, "vd", 1)]),
    (15, 6.6, 15, 10, EXT, [(7.4, 9.3, "pv", 1)]),
    (0, 3.2, 6.4, 3.2, INT, [(2.6, 3.4, "p", -1)]),            # dormitorio 2 / estar
    (6.4, 0, 6.4, 3.2, PAT, [(0.6, 2.6, "v", 1)]),             # dormitorio 2 / patio
    (9, 0, 9, 3.2, PAT, [(0.6, 2.6, "v", 1)]),                 # patio / dormitorio principal
    (6.4, 3.2, 9, 3.2, PAT, [(6.7, 8.7, "v", 1)]),             # patio / estudio
    (9, 3.2, 15, 3.2, INT, [(9.25, 10.0, "p", -1)]),           # dormitorio principal / pasarela
    (3.8, 3.2, 3.8, 4.8, INT, []),                             # estar / baño 1
    (3.8, 4.8, 6.4, 4.8, INT, [(4.05, 4.75, "p", 1)]),         # baño 1 / hall
    (0, 6.6, 3.8, 6.6, INT, [(2.75, 3.5, "p", 1)]),            # estar / dormitorio 3
    (3.8, 6.6, 3.8, 10, INT, []),                              # dormitorio 3 / escalera
    (9, 7.8, 9, 10, INT, []),                                  # estudio / baño 2
    (9, 7.8, 11.6, 7.8, INT, [(9.6, 10.3, "p", 1)]),           # pasillo / baño 2
    (11.6, 6.6, 11.6, 10, INT, [(6.8, 7.55, "p", 1)]),         # dormitorio 1
]

# Barandas (líneas finas dobles)
BARANDAS_1P = [
    (10.2, 3.2, 10.2, 6.6),   # borde pasarela
    (10.2, 6.6, 15, 6.6),     # sobre V3 invertida
    (6.4, 6.6, 6.4, 10),      # escalera / estudio
    (3.8, 6.6, 5.2, 6.6),     # escalera / hall
    (-1.2, 0, -1.2, 6.6), (-1.2, 6.6, 0, 6.6), (-1.2, 0, 0, 0),           # balcón frontal
    (16.5, 6.6, 16.5, 10), (15, 6.6, 16.5, 6.6), (15, 10, 16.5, 10),      # balcón trasero
]

LOCALES_PB = [
    ("COCHERA", 3.2, 1.6, "6,40 x 3,20"),
    ("HALL", 1.9, 4.9, "3,80 x 3,40"),
    ("DORMITORIO\nPB", 1.9, 8.3, "3,80 x 3,40"),
    ("TOILETTE", 5.1, 4.0, "2,60 x 1,60"),
    ("PASILLO", 4.75, 5.75, ""),
    ("PATIO\nINTERNO", 7.7, 1.6, "2,60 x 3,20"),
    ("COCINA -\nCOMEDOR", 7.7, 5.2, "2,60 x 6,80"),
    ("LIVING - COMEDOR", 12.0, 7.3, "6,00 x 6,80"),
    ("GALERÍA\nsemicubierta", 12.0, 1.6, "6,00 x 3,20"),
]
LOCALES_1P = [
    ("DORMITORIO 2", 3.2, 1.6, "6,40 x 3,20"),
    ("ESTAR\nÍNTIMO", 1.9, 4.9, "3,80 x 3,40"),
    ("DORMITORIO 3", 1.9, 8.3, "3,80 x 3,40"),
    ("BAÑO 1", 5.1, 4.0, "lucarna"),
    ("HALL", 4.9, 5.75, ""),
    ("ESTUDIO", 7.7, 5.0, "2,60 x 6,80"),
    ("DORMITORIO\nPRINCIPAL", 12.0, 1.6, "6,00 x 3,20"),
    ("BAÑO 2", 10.3, 9.6, ""),
    ("DORMITORIO 1", 13.3, 8.3, "3,40 x 3,40"),
    ("PASILLO", 10.3, 7.2, ""),
]


# ------------------------------------------------------------------ helpers
def _rect_muro(ax, x1, y1, x2, y2, t, color, z, alpha):
    if y1 == y2:   # horizontal
        xa, xb = min(x1, x2), max(x1, x2)
        ax.add_patch(Rectangle((xa - t / 2 if xa in (0, 15) else xa, y1 - t / 2),
                               (xb - xa) + (t / 2 if xa in (0, 15) else 0) + (t / 2 if xb in (0, 15) else 0), t,
                               fc=color, ec="none", zorder=z, alpha=alpha))
    else:
        ya, yb = min(y1, y2), max(y1, y2)
        ax.add_patch(Rectangle((x1 - t / 2, ya), t, yb - ya, fc=color, ec="none", zorder=z, alpha=alpha))


def dibujar_muros(ax, muros, color=GRIS_MURO, alpha=1.0, z=3, aberturas=True, lw=0.6):
    for (x1, y1, x2, y2, t, ops) in muros:
        horiz = (y1 == y2)
        a0, a1 = (x1, x2) if horiz else (y1, y2)
        cortes = sorted(ops)
        pos = a0
        segs = []
        for (a, b, tipo, lado) in cortes:
            segs.append((pos, a))
            pos = b
        segs.append((pos, a1))
        for (s, e) in segs:
            if e - s <= 1e-6:
                continue
            if horiz:
                _rect_muro(ax, s, y1, e, y1, t, color, z, alpha)
            else:
                _rect_muro(ax, x1, s, x1, e, t, color, z, alpha)
        if not aberturas:
            continue
        for (a, b, tipo, lado) in cortes:
            _abertura(ax, horiz, x1, y1, a, b, t, tipo, lado, alpha, z, lw)


def _abertura(ax, horiz, x1, y1, a, b, t, tipo, lado, alpha, z, lw):
    c = "#222222"
    if tipo in ("v", "vd", "pv"):
        # marco + doble línea de vidrio
        for off in (-t / 2, t / 2):
            if horiz:
                ax.plot([a, b], [y1 + off, y1 + off], color=c, lw=lw * 0.8, alpha=alpha, zorder=z)
            else:
                ax.plot([x1 + off, x1 + off], [a, b], color=c, lw=lw * 0.8, alpha=alpha, zorder=z)
        for off in (-0.03, 0.03):
            if horiz:
                ax.plot([a, b], [y1 + off, y1 + off], color="#2b6cb0", lw=lw * 1.1, alpha=alpha, zorder=z)
            else:
                ax.plot([x1 + off, x1 + off], [a, b], color="#2b6cb0", lw=lw * 1.1, alpha=alpha, zorder=z)
        if tipo == "pv":
            # hojas corredizas
            m = (a + b) / 2
            if horiz:
                ax.plot([a, m + .1], [y1 - .06, y1 - .06], color=c, lw=lw * 1.4, alpha=alpha, zorder=z)
                ax.plot([m - .1, b], [y1 + .06, y1 + .06], color=c, lw=lw * 1.4, alpha=alpha, zorder=z)
            else:
                ax.plot([x1 - .06, x1 - .06], [a, m + .1], color=c, lw=lw * 1.4, alpha=alpha, zorder=z)
                ax.plot([x1 + .06, x1 + .06], [m - .1, b], color=c, lw=lw * 1.4, alpha=alpha, zorder=z)
    elif tipo == "p":
        w = b - a
        if horiz:
            ang0 = 90 if lado > 0 else 270
            ax.plot([a, a], [y1, y1 + lado * w], color=c, lw=lw, alpha=alpha, zorder=z)
            ax.add_patch(Arc((a, y1), 2 * w, 2 * w, theta1=0 if lado > 0 else 270,
                             theta2=90 if lado > 0 else 360, color=c, lw=lw * .6, alpha=alpha, zorder=z))
        else:
            ax.plot([x1, x1 + lado * w], [a, a], color=c, lw=lw, alpha=alpha, zorder=z)
            ax.add_patch(Arc((x1, a), 2 * w, 2 * w, theta1=0 if lado > 0 else 90,
                             theta2=90 if lado > 0 else 180, color=c, lw=lw * .6, alpha=alpha, zorder=z))
    elif tipo == "po":
        if horiz:
            ax.plot([a, b], [y1, y1], color=c, lw=lw * 1.6, ls=(0, (4, 2)), alpha=alpha, zorder=z)
        else:
            ax.plot([x1, x1], [a, b], color=c, lw=lw * 1.6, ls=(0, (4, 2)), alpha=alpha, zorder=z)


def dibujar_escalera(ax, piso, alpha=1.0, z=2, lw=0.5):
    """Escalera en U: tramo 1 (x 3.8-5.0) sube en +y, descanso y>=8.96, tramo 2 (x 5.2-6.4) baja en -y."""
    c = "#333333"
    pas = 0.28
    y0 = 7.0
    ys = [y0 + i * pas for i in range(8)]          # 7 pedadas
    # zanca central
    ax.plot([5.1, 5.1], [y0, 8.96], color=c, lw=lw * 1.5, alpha=alpha, zorder=z)
    ax.plot([3.8, 6.4], [8.96, 8.96], color=c, lw=lw, alpha=alpha, zorder=z)
    for yy in ys:
        if piso == "PB":
            if yy < 8.2:
                ax.plot([3.8, 5.0], [yy, yy], color=c, lw=lw, alpha=alpha, zorder=z)
        else:
            ax.plot([3.8, 5.0], [yy, yy], color=c, lw=lw, alpha=alpha, zorder=z)
            ax.plot([5.2, 6.4], [yy, yy], color=c, lw=lw, alpha=alpha, zorder=z)
    if piso == "PB":
        # línea de corte
        ax.plot([3.8, 5.0], [8.05, 8.55], color=c, lw=lw, alpha=alpha, zorder=z)
        ax.annotate("", xy=(4.4, 8.4), xytext=(4.4, 7.05),
                    arrowprops=dict(arrowstyle="-|>", color="#b00020", lw=1.0), zorder=z + 1)
        ax.text(4.4, 6.82, "SUBE", ha="center", va="center", fontsize=5.5, color="#b00020", alpha=alpha, zorder=z + 1)
        # tramo 2 visto arriba en trazos
        for yy in ys:
            ax.plot([5.2, 6.4], [yy, yy], color=c, lw=lw * .5, ls=(0, (2, 2)), alpha=alpha * .7, zorder=z)
    else:
        ax.annotate("", xy=(5.8, 7.05), xytext=(5.8, 8.8),
                    arrowprops=dict(arrowstyle="<|-", color="#b00020", lw=1.0), zorder=z + 1)
        ax.text(5.8, 6.82, "BAJA", ha="center", va="center", fontsize=5.5, color="#b00020", alpha=alpha, zorder=z + 1)


def dibujar_pleno(ax, alpha=1.0, z=4):
    x0, y0, x1, y1 = 5.8, 4.8, 6.4, 5.4
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#fde2e4", ec="#9d0208", lw=0.8, hatch="xxxx", alpha=alpha, zorder=z))
    ax.text((x0 + x1) / 2, y1 + 0.12, "PLENO", ha="center", va="bottom", fontsize=5, color="#9d0208", zorder=z + 1, alpha=alpha)


def dibujar_terreno(ax, piso, alpha=1.0, etiquetas=True):
    """Lote 10,00 x 24,00: retiro de frente 3,00 m y patio de fondo 6,00 m."""
    # jardín de frente y patio de fondo
    ax.add_patch(Rectangle((-3, 0), 3, 10, fc=VERDE, ec="none", alpha=0.55 * alpha, zorder=0))
    ax.add_patch(Rectangle((15, 0), 6, 10, fc=VERDE, ec="none", alpha=0.55 * alpha, zorder=0))
    if piso == "PB":
        ax.add_patch(Rectangle((6.4, 0), 2.6, 3.2, fc=VERDE, ec="none", alpha=0.75 * alpha, zorder=0))
        # vereda de acceso
        ax.add_patch(Rectangle((-3, 4.3), 3, 1.2, fc="#e9e3d5", ec="none", alpha=alpha, zorder=0.5))
        ax.add_patch(Rectangle((-3, 0.3), 3, 2.6, fc="#e9e3d5", ec="none", alpha=alpha, zorder=0.5))
    # límites de lote
    kw = dict(color="#555555", lw=0.6, ls=(0, (8, 2, 1, 2)), alpha=alpha, zorder=1)
    ax.plot([-3, 21], [-.15, -.15], **kw)
    ax.plot([-3, 21], [10.15, 10.15], **kw)
    ax.plot([-3, -3], [-.15, 10.15], color="#555555", lw=1.0, alpha=alpha, zorder=1)
    ax.plot([21, 21], [-.15, 10.15], **kw)
    if etiquetas:
        ax.text(-5.7, 5, "LÍNEA MUNICIPAL - VEREDA - CALLE", rotation=90, ha="center", va="center",
                fontsize=6, color="#555555", alpha=alpha, clip_on=True)
        ax.text(-1.5, 8.3, "JARDÍN\nDE FRENTE\n(patio externo)", ha="center", va="center", fontsize=5.5, color="#2d6a4f", alpha=alpha, zorder=2)
        ax.text(18.0, 5.0, "PATIO DE FONDO\n(patio externo)\n6,00 x 10,00", ha="center", va="center", fontsize=6, color="#2d6a4f", alpha=alpha, zorder=2)
        ax.text(7.5, -0.55, "MEDIANERA", ha="center", va="center", fontsize=5, color="#555555", alpha=alpha)
        ax.text(7.5, 10.55, "MEDIANERA", ha="center", va="center", fontsize=5, color="#555555", alpha=alpha)


def dibujar_vacio(ax, r, texto, alpha=1.0, z=1, color="#6c757d"):
    x0, y0, x1, y1 = r
    ax.plot([x0, x1], [y0, y1], color=color, lw=0.5, alpha=alpha, zorder=z)
    ax.plot([x0, x1], [y1, y0], color=color, lw=0.5, alpha=alpha, zorder=z)
    if texto:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2, texto, ha="center", va="center", fontsize=6, color=color,
                bbox=dict(fc="white", ec="none", alpha=0.85 * alpha, pad=1), alpha=alpha, zorder=z + 1)


def dibujar_locales(ax, locales, alpha=1.0, fs=6.5, z=6):
    for (n, x, y, dim) in locales:
        ax.text(x, y, n, ha="center", va="center", fontsize=fs, weight="bold", color="#222", alpha=alpha, zorder=z, linespacing=1.0)
        if dim:
            off = 0.33 + 0.18 * n.count("\n")
            ax.text(x, y - off, dim, ha="center", va="center", fontsize=fs * .8, color="#444", alpha=alpha, zorder=z)


# ------------------------------------------------------------------ cotas
def cota(ax, p1, p2, off, txt=None, fs=6, color="#1d3557", alpha=1.0, z=7, ext=True):
    """Cota con trazo inclinado (estilo arquitectura). off: desplazamiento perpendicular."""
    (x1, y1), (x2, y2) = p1, p2
    horiz = abs(y1 - y2) < 1e-9
    if txt is None:
        d = abs(x2 - x1) if horiz else abs(y2 - y1)
        txt = f"{d:.2f}".replace(".", ",")
    kw = dict(color=color, lw=0.5, alpha=alpha, zorder=z)
    tk = 0.12
    if horiz:
        yl = y1 + off
        ax.plot([x1, x2], [yl, yl], **kw)
        if ext:
            for x in (x1, x2):
                ax.plot([x, x], [y1 + (0.15 if off > 0 else -0.15), yl + (0.12 if off > 0 else -0.12)], color=color, lw=0.35, alpha=alpha, zorder=z)
        for x in (x1, x2):
            ax.plot([x - tk, x + tk], [yl - tk, yl + tk], color=color, lw=0.9, alpha=alpha, zorder=z)
        ax.text((x1 + x2) / 2, yl + 0.08, txt, ha="center", va="bottom", fontsize=fs, color=color, alpha=alpha, zorder=z)
    else:
        xl = x1 + off
        ax.plot([xl, xl], [y1, y2], **kw)
        if ext:
            for y in (y1, y2):
                ax.plot([x1 + (0.15 if off > 0 else -0.15), xl + (0.12 if off > 0 else -0.12)], [y, y], color=color, lw=0.35, alpha=alpha, zorder=z)
        for y in (y1, y2):
            ax.plot([xl - tk, xl + tk], [y - tk, y + tk], color=color, lw=0.9, alpha=alpha, zorder=z)
        ax.text(xl - 0.08, (y1 + y2) / 2, txt, ha="right", va="center", rotation=90, fontsize=fs, color=color, alpha=alpha, zorder=z)


def cadena_x(ax, xs, y, off, **kw):
    for a, b in zip(xs[:-1], xs[1:]):
        cota(ax, (a, y), (b, y), off, **kw)


def cadena_y(ax, ys, x, off, **kw):
    for a, b in zip(ys[:-1], ys[1:]):
        cota(ax, (x, a), (x, b), off, **kw)


def cotas_arquitectura(ax, piso, alpha=1.0, fs=6):
    kw = dict(alpha=alpha, fs=fs)
    # inferior: parciales y total
    if piso == "PB":
        cadena_x(ax, [-3, 0, 3.8, 6.4, 9, 15, 21], -0.15, -0.9, **kw)
    else:
        cadena_x(ax, [-3, -1.2, 0, 3.8, 6.4, 9, 15, 16.5, 21], -0.15, -0.9, **kw)
    cota(ax, (0, -0.15), (15, -0.15), -1.75, "15,00 (cubierto)", **kw)
    cota(ax, (-3, -0.15), (21, -0.15), -2.5, "24,00 (lote)", **kw)
    # izquierda
    cadena_y(ax, [0, 3.2, 6.6, 10], -3, -0.9, **kw)
    cota(ax, (-3, 0), (-3, 10), -1.7, "10,00", **kw)
    # superior: cotas interiores
    if piso == "PB":
        cadena_x(ax, [3.8, 5.1, 6.4], 10.15, 0.75, **kw)
        cota(ax, (9, 10.15), (15, 10.15), 0.75, "6,00 (living)", **kw)
        cadena_y(ax, [3.2, 4.8, 6.6], 6.4, 0.6, **kw)
        cadena_y(ax, [4.3, 5.5], 0, -0.55, fs=fs * .85, alpha=alpha)
        ax.text(-0.5, 4.9, "ACCESO", rotation=90, ha="center", va="center", fontsize=5, color="#b00020", alpha=alpha)
    else:
        cadena_x(ax, [9, 11.6, 15, 16.5], 10.15, 0.75, **kw)
        cadena_x(ax, [9, 10.2, 15], 3.2, 0.3, fs=fs * .9, alpha=alpha, ext=False)
        cadena_y(ax, [3.2, 4.8, 6.6], 6.4, 0.6, **kw)
        cadena_y(ax, [6.6, 7.8, 10], 11.6, -0.25, fs=fs * .85, alpha=alpha, ext=False)
    # cotas de ventanas/aberturas en fachada contrafrente
    cadena_y(ax, [0, 3.2, 6.6, 10], 21, 0.6, **kw)


def niveles(ax, piso, alpha=1.0):
    def nv(x, y, t):
        ax.add_patch(Polygon([[x, y], [x - .18, y + .3], [x + .18, y + .3]], closed=True, fc="white", ec="#b00020", lw=.6, zorder=8, alpha=alpha))
        ax.text(x + .25, y + .15, t, fontsize=5, color="#b00020", va="center", zorder=8, alpha=alpha)
    if piso == "PB":
        nv(1.0, 4.0, "NPT ±0,00"); nv(12.5, 5.5, "NPT ±0,00"); nv(-1.8, 2.0, "NT -0,05"); nv(13.5, 0.6, "NPT -0,05")
    else:
        nv(1.0, 4.0, "NPT +3,00"); nv(13.2, 7.2, "NPT +3,00"); nv(-0.6, 4.9, "+2,90"); nv(15.8, 7.0, "+2,90")

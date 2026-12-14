"""Cortes esquemáticos que explican la LOSA BAJA con VIGAS INVERTIDAS."""
from matplotlib.patches import Rectangle, Polygon, Circle

HORM = "#bfbfbf"
HORM_EC = "#333333"
RELL = "#f3e3c3"
INV = "#f6bd60"


def _h(ax, x0, y0, x1, y1, fc=HORM, ec=HORM_EC, hatch=None, lw=0.6, z=3):
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=fc, ec=ec, lw=lw, hatch=hatch, zorder=z))


def _nivel(ax, x, y, t, color="#b00020", fs=5.5, izq=False):
    ax.add_patch(Polygon([[x, y], [x - .12, y + .2], [x + .12, y + .2]], closed=True, fc="white", ec=color, lw=.6, zorder=9))
    ax.plot([x - .35, x + .35], [y, y], color=color, lw=.5, zorder=9)
    ax.text(x + (-.2 if izq else .2), y + .12, t, fontsize=fs, color=color, ha="right" if izq else "left", va="center", zorder=9)


def _nota(ax, xy, xytext, t, fs=5.8, color="#14213d"):
    ax.annotate(t, xy=xy, xytext=xytext, fontsize=fs, color=color, ha="center", va="center", zorder=12,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=0.6, shrinkA=2, shrinkB=1),
                bbox=dict(fc="white", ec=color, lw=0.5, pad=1.2))


def corte_AA(ax, ox=0.0, oy=0.0):
    """Corte A-A: longitudinal por baño 2 / dormitorio 1 (y = 8,30). x real 6,4 -> 16,5."""
    X = lambda x: ox + (x - 6.4)
    Y = lambda y: oy + y
    # terreno / piso PB
    _h(ax, X(6.0), Y(-0.35), X(17.0), Y(0.0), fc="#e5e5e5", ec="#555", hatch="////", lw=.4)
    # --- zona cocina (losa normal)
    _h(ax, X(6.5), Y(2.83), X(8.9), Y(2.95))                    # L2 h=12
    _h(ax, X(6.3), Y(2.55), X(6.5), Y(2.95))                    # V9
    _h(ax, X(8.9), Y(2.55), X(9.1), Y(2.95))                    # V10
    _h(ax, X(6.5), Y(2.95), X(8.9), Y(3.0), fc="#d9d9d9", lw=.3)  # piso
    # --- losa baja L3 y L4
    _h(ax, X(9.1), Y(2.55), X(11.5), Y(2.67))                   # L3
    _h(ax, X(11.5), Y(2.55), X(11.7), Y(2.95), fc=INV)          # V11 invertida enrasada
    _h(ax, X(11.7), Y(2.55), X(14.9), Y(2.67))                  # L4
    _h(ax, X(14.9), Y(2.55), X(15.1), Y(2.95), fc=INV)          # V13
    _h(ax, X(15.1), Y(2.55), X(16.5), Y(2.70))                  # LV3 balcón
    for (a, b) in [(9.1, 11.5), (11.7, 14.9)]:
        _h(ax, X(a), Y(2.67), X(b), Y(2.95), fc=RELL, ec="#b08968", hatch="..", lw=.3)
        _h(ax, X(a), Y(2.95), X(b), Y(3.0), fc="#d9d9d9", lw=.3)
    _h(ax, X(15.1), Y(2.70), X(16.5), Y(2.88), fc=RELL, ec="#b08968", hatch="..", lw=.3)   # carpeta con pendiente
    # desagüe del baño dentro del relleno
    ax.plot([X(9.6), X(11.2)], [Y(2.80), Y(2.76)], color="#0077b6", lw=2.2, zorder=6)
    ax.add_patch(Circle((X(10.6), Y(2.81)), 0.06, fc="#0077b6", zorder=7))
    # muros planta alta
    for (a, b) in [(8.93, 9.07), (11.53, 11.67)]:
        _h(ax, X(a), Y(3.0), X(b), Y(5.75), fc="#ececec", ec="#555", hatch="xxx", lw=.4)
    _h(ax, X(14.85), Y(5.2), X(15.15), Y(5.75), fc="#ececec", ec="#555", hatch="xxx", lw=.4)
    ax.plot([X(15.0), X(15.0)], [Y(3.0), Y(5.2)], color="#2b6cb0", lw=1.4, zorder=4)   # puerta-ventana
    # baranda balcón
    ax.plot([X(16.45), X(16.45)], [Y(2.88), Y(3.9)], color="#444", lw=1.2, zorder=4)
    # techo
    _h(ax, X(6.3), Y(5.88), X(15.1), Y(6.0))
    for x in (6.4, 9.0, 15.0):
        _h(ax, X(x - .1), Y(5.5), X(x + .1), Y(5.88))
    # muros PB (medianera/cerramientos en vista)
    _h(ax, X(14.85), Y(0.0), X(15.15), Y(0.4), fc="#ececec", ec="#555", hatch="xxx", lw=.4)
    ax.plot([X(15.0), X(15.0)], [Y(0.4), Y(2.55)], color="#2b6cb0", lw=1.4, zorder=4)
    # cielorraso living plano
    ax.plot([X(9.1), X(14.9)], [Y(2.53), Y(2.53)], color="#e63946", lw=1.2, ls=(0, (4, 2)), zorder=8)
    # textos
    ax.text(X(7.7), Y(1.3), "COCINA", ha="center", fontsize=6.5, weight="bold")
    ax.text(X(12.0), Y(1.3), "LIVING", ha="center", fontsize=6.5, weight="bold")
    ax.text(X(10.3), Y(4.2), "BAÑO 2", ha="center", fontsize=6.5, weight="bold")
    ax.text(X(13.3), Y(4.2), "DORMITORIO 1", ha="center", fontsize=6.5, weight="bold")
    ax.text(X(15.8), Y(3.4), "BALCÓN\nLV3", ha="center", fontsize=5.5, weight="bold")
    _nota(ax, (X(9.0), Y(2.6)), (X(7.7), Y(2.0)), "V10 cuelga\n(losa normal L2)")
    _nota(ax, (X(11.6), Y(2.75)), (X(11.6), Y(1.95)), "V11 INVERTIDA\nenrasada con el piso")
    _nota(ax, (X(10.4), Y(2.79)), (X(10.0), Y(3.7)), "desagües en el relleno", color="#0077b6")
    _nota(ax, (X(13.2), Y(2.53)), (X(13.4), Y(1.75)), "cielorraso del living\nPLANO: sin vigas", color="#e63946")
    _nota(ax, (X(13.3), Y(2.61)), (X(13.4), Y(3.55)), "L4 losa baja (apoya\nen la parte inferior de la viga)")
    _nivel(ax, X(6.9), Y(3.0), "NPT +3,00", izq=False)
    _nivel(ax, X(16.0), Y(2.88), "+2,88")
    _nivel(ax, X(6.9), Y(2.55), "+2,55", izq=False)
    _nivel(ax, X(6.9), Y(0.0), "±0,00", izq=False)
    ax.text(X(11.4), Y(6.45), "CORTE A-A  (por baño 2 y dormitorio 1)", ha="center", fontsize=8, weight="bold")


def corte_BB(ax, ox=0.0, oy=0.0):
    """Corte B-B: transversal por la doble altura y el dormitorio 1 (x = 12,50). y real 0 -> 10."""
    X = lambda y: ox + y
    Y = lambda z: oy + z
    _h(ax, X(-0.3), Y(-0.35), X(10.4), Y(0.0), fc="#e5e5e5", ec="#555", hatch="////", lw=.4)
    # medianeras
    for (a, b) in [(-0.15, 0.15), (9.85, 10.15)]:
        _h(ax, X(a), Y(0.0), X(b), Y(6.0), fc="#ececec", ec="#555", hatch="xxx", lw=.4, z=2)
    # entrepiso lado dormitorio principal (losa normal L11 + V5)
    _h(ax, X(0.15), Y(2.83), X(3.1), Y(2.95))
    _h(ax, X(3.1), Y(2.40), X(3.3), Y(2.95))                    # V5 (20x55)
    _h(ax, X(0.15), Y(2.95), X(3.1), Y(3.0), fc="#d9d9d9", lw=.3)
    _h(ax, X(3.13), Y(3.0), X(3.27), Y(5.75), fc="#ececec", ec="#555", hatch="xxx", lw=.4)  # muro dormitorio
    # doble altura: sin losa entre 3,2 y 6,6
    ax.text(X(4.9), Y(3.6), "DOBLE\nALTURA", ha="center", fontsize=7, weight="bold", color="#6c757d")
    # V3 invertida + baranda
    _h(ax, X(6.5), Y(2.55), X(6.7), Y(3.10), fc=INV)
    _h(ax, X(6.7), Y(2.55), X(9.85), Y(2.67))                   # L4 losa baja
    _h(ax, X(6.7), Y(2.67), X(9.85), Y(2.95), fc=RELL, ec="#b08968", hatch="..", lw=.3)
    _h(ax, X(6.7), Y(2.95), X(9.85), Y(3.0), fc="#d9d9d9", lw=.3)
    ax.plot([X(6.6), X(6.6)], [Y(3.10), Y(4.0)], color="#2b6cb0", lw=2.0, zorder=4)  # baranda vidrio
    _h(ax, X(9.65), Y(2.55), X(9.85), Y(2.95), fc=INV)          # V1 (losa baja)
    # techo
    _h(ax, X(0.15), Y(5.88), X(9.85), Y(6.0))
    for y in (3.2, 6.6):
        _h(ax, X(y - .1), Y(5.4), X(y + .1), Y(5.88))
    ax.plot([X(0.2), X(9.8)], [Y(2.53), Y(2.53)], color="none")
    ax.plot([X(3.3), X(9.8)], [Y(2.50), Y(2.50)], color="#e63946", lw=1.0, ls=(0, (4, 2)), zorder=8)
    ax.text(X(1.6), Y(1.3), "GALERÍA", ha="center", fontsize=6.5, weight="bold")
    ax.text(X(6.4), Y(1.3), "LIVING", ha="center", fontsize=6.5, weight="bold")
    ax.text(X(1.6), Y(4.2), "DORM.\nPRINCIPAL", ha="center", fontsize=6, weight="bold")
    ax.text(X(8.3), Y(4.2), "DORMITORIO 1", ha="center", fontsize=6.5, weight="bold")
    _nota(ax, (X(6.6), Y(3.05)), (X(5.0), Y(2.0)), "V3 INVERTIDA 20x55:\nsobresale 10 cm y es\nel zócalo de la baranda")
    _nota(ax, (X(8.0), Y(2.6)), (X(8.3), Y(1.75)), "L4 losa baja")
    _nivel(ax, X(7.4), Y(3.0), "+3,00")
    _nivel(ax, X(7.4), Y(2.40), "+2,55 cielorraso")
    ax.text(X(5.0), Y(6.45), "CORTE B-B  (por la doble altura)", ha="center", fontsize=8, weight="bold")


def dibujar_cortes(ax):
    corte_AA(ax, ox=0.0, oy=0.0)
    corte_BB(ax, ox=11.6, oy=0.0)
    ax.set_xlim(-0.6, 22.2)
    ax.set_ylim(-0.6, 6.9)
    ax.set_aspect("equal")
    ax.axis("off")

"""Dibujo de la estructura: ejes, columnas, vigas, losas, huecos y cotas."""
from matplotlib.patches import Rectangle, Circle, FancyArrowPatch
import modelo as M
import arquitectura as A

AZUL = "#1d4e89"
VIGA_FC = "#a9cbe8"
VIGA_EC = "#0b3c6f"
INV_FC = "#f6bd60"
INV_EC = "#c1121f"
HI_FC = "#ffd166"
HI_EC = "#e63946"
LB_FC = "#ffe8cc"
VOL_FC = "#e9f5db"
LOSA_TXT = "#14213d"


def f(v):
    return f"{v:.2f}".replace(".", ",")


# ------------------------------------------------------------------ ejes
def dibujar_ejes(ax, alpha=1.0, hi=False, z=1.5):
    col = "#e63946" if hi else "#7a7a7a"
    for n, x in M.EJES_X.items():
        ax.plot([x, x], [-1.4, 11.4], color=col, lw=0.5, ls=(0, (10, 3, 2, 3)), alpha=alpha, zorder=z)
        ax.add_patch(Circle((x, 11.75), 0.33, fc="white", ec=col, lw=0.8, alpha=alpha, zorder=z + 6))
        ax.text(x, 11.75, n, ha="center", va="center", fontsize=7, weight="bold", color=col, alpha=alpha, zorder=z + 7)
    for n, y in M.EJES_Y.items():
        ax.plot([-1.8, 16.9], [y, y], color=col, lw=0.5, ls=(0, (10, 3, 2, 3)), alpha=alpha, zorder=z)
        ax.add_patch(Circle((17.25, y), 0.33, fc="white", ec=col, lw=0.8, alpha=alpha, zorder=z + 6))
        ax.text(17.25, y, n, ha="center", va="center", fontsize=7, weight="bold", color=col, alpha=alpha, zorder=z + 7)


# ------------------------------------------------------------------ columnas
def dibujar_columnas(ax, nombres=None, hi=(), alpha=1.0, etiquetas=True, fs=6.5, z=20):
    for n, c in M.COLUMNAS.items():
        if nombres is not None and n not in nombres:
            continue
        b, d = c["b"] * 1.4, c["d"] * 1.4   # se exagera levemente para que se lea a escala de video/plano
        h = n in hi
        ax.add_patch(Rectangle((c["x"] - b / 2, c["y"] - d / 2), b, d, fc="#e63946" if h else "black",
                               ec="#e63946" if h else "black", lw=0.6, alpha=alpha, zorder=z))
        if etiquetas:
            dx = 0.22 if c["x"] < 15 else -0.22
            ha = "left" if c["x"] < 15 else "right"
            dy = 0.22 if c["y"] < 10 else -0.22
            va = "bottom" if c["y"] < 10 else "top"
            ax.text(c["x"] + dx, c["y"] + dy, n, ha=ha, va=va, fontsize=fs, weight="bold",
                    color="#e63946" if h else "black", alpha=alpha, zorder=z + 1,
                    bbox=dict(fc="white", ec="none", pad=0.4, alpha=0.75 * alpha))


# ------------------------------------------------------------------ vigas
def _rect_viga(v):
    b = v["b"]
    if v["y1"] == v["y2"]:
        return (min(v["x1"], v["x2"]), v["y1"] - b / 2, abs(v["x2"] - v["x1"]), b)
    return (v["x1"] - b / 2, min(v["y1"], v["y2"]), b, abs(v["y2"] - v["y1"]))


def dibujar_vigas(ax, vigas, nombres=None, hi=(), alpha=1.0, etiquetas=True, fs=6, z=15):
    for n, v in vigas.items():
        if nombres is not None and n not in nombres:
            continue
        x, y, w, hgt = _rect_viga(v)
        h = n in hi
        inv = v["tipo"] == "invertida"
        fc = HI_FC if h else (INV_FC if inv else VIGA_FC)
        ec = HI_EC if h else (INV_EC if inv else VIGA_EC)
        ax.add_patch(Rectangle((x, y), w, hgt, fc=fc, ec=ec, lw=0.9 if h else 0.6,
                               ls=(0, (3, 1.5)) if inv else "-", hatch="////" if inv else None,
                               alpha=alpha, zorder=z))
        if not etiquetas:
            continue
        horiz = v["y1"] == v["y2"]
        t = v["lt"]
        if horiz:
            px = v["x1"] + (v["x2"] - v["x1"]) * t
            py = v["y1"] + v["lado"] * 0.32
            rot = 0
        else:
            px = v["x1"] + v["lado"] * 0.32
            py = v["y1"] + (v["y2"] - v["y1"]) * t
            rot = 90
        txt = f"{n} ({int(v['b']*100)}x{int(v['h']*100)})"
        if inv:
            txt += " INV."
        ax.text(px, py, txt, ha="center", va="center", rotation=rot, fontsize=fs, weight="bold",
                color=HI_EC if h else (INV_EC if inv else VIGA_EC), alpha=alpha, zorder=z + 2,
                bbox=dict(fc="white", ec="none", pad=0.3, alpha=0.85 * alpha))


# ------------------------------------------------------------------ losas
def _flecha(ax, p1, p2, color, alpha, z, doble=True, lw=0.9):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="<|-|>" if doble else "-|>", mutation_scale=7,
                                 color=color, lw=lw, alpha=alpha, zorder=z))


def dibujar_losas(ax, losas, nombres=None, hi=(), alpha=1.0, etiquetas=True, fs=6, z=10, flechas=True):
    for n, l in losas.items():
        if nombres is not None and n not in nombres:
            continue
        x0, y0, x1, y1 = l["r"]
        h = n in hi
        col = HI_EC if h else LOSA_TXT
        lx, ly = x1 - x0, y1 - y0
        fc = None
        if l["lb"]:
            fc = LB_FC
        if l["tipo"] == "voladizo":
            fc = "#d8f3dc" if not l["lb"] else LB_FC
        if h:
            fc = "#fff3b0"
        if fc:
            ax.add_patch(Rectangle((x0, y0), lx, ly, fc=fc, ec="none", alpha=0.85 * alpha, zorder=z - 2))
        if l["lb"]:
            ax.add_patch(Rectangle((x0, y0), lx, ly, fc="none", ec="#f4a261", lw=0, hatch="...", alpha=0.6 * alpha, zorder=z - 1))
        if l["tipo"] == "voladizo":
            ax.add_patch(Rectangle((x0, y0), lx, ly, fc="none", ec=col, lw=0.8, alpha=alpha, zorder=z))
        for (hx0, hy0, hx1, hy1) in l["huecos"]:
            ax.add_patch(Rectangle((hx0, hy0), hx1 - hx0, hy1 - hy0, fc="white", ec="#9d0208", lw=0.8, alpha=alpha, zorder=z + 1))
            ax.plot([hx0, hx1], [hy0, hy1], color="#9d0208", lw=0.5, alpha=alpha, zorder=z + 1)
            ax.plot([hx0, hx1], [hy1, hy0], color="#9d0208", lw=0.5, alpha=alpha, zorder=z + 1)
            # barras de refuerzo alrededor del hueco
            e = 0.12
            ax.add_patch(Rectangle((hx0 - e, hy0 - e), hx1 - hx0 + 2 * e, hy1 - hy0 + 2 * e, fc="none",
                                   ec="#9d0208", lw=0.5, ls=(0, (2, 1)), alpha=alpha, zorder=z + 1))
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if flechas:
            m = 0.30 if min(lx, ly) >= 2.0 else 0.25
            if l["tipo"] == "cruzada":
                ex = lx * 0.5 - m
                ey = ly * 0.5 - m
                _flecha(ax, (cx - ex, cy), (cx + ex, cy), col, alpha, z)
                _flecha(ax, (cx, cy - ey), (cx, cy + ey), col, alpha, z)
            elif l["tipo"] == "uni":
                if l["dir"] == "y":
                    _flecha(ax, (cx + lx * .18, y0 + m), (cx + lx * .18, y1 - m), col, alpha, z)
                else:
                    _flecha(ax, (x0 + m, cy), (x1 - m, cy), col, alpha, z)
            elif l["tipo"] == "voladizo":
                d = l["dir"]
                if d == "-x":
                    p1, p2 = (x1 - 0.05, cy - ly * .25), (x0 + 0.12, cy - ly * .25)
                elif d == "+x":
                    p1, p2 = (x0 + 0.05, cy - ly * .25), (x1 - 0.12, cy - ly * .25)
                _flecha(ax, p1, p2, col, alpha, z, doble=False, lw=1.1)
                # empotramiento: trazo grueso sobre el borde apoyado
                xe = x1 if d == "-x" else x0
                ax.plot([xe, xe], [y0, y1], color=col, lw=2.2, alpha=alpha, zorder=z + 1)
        if etiquetas:
            if l["tipo"] == "voladizo":
                txt = f"{n}\nvoladizo {f(lx)}  h={int(l['h']*100)}"
                tx, ty = cx, cy + ly * 0.18
                rot = 0
            elif l["tipo"] == "uni":
                txt = f"{n}  {f(lx)} x {f(ly)}\nunidireccional  h={int(l['h']*100)}"
                tx, ty, rot = cx - lx * .12, cy, 0
            else:
                txt = f"{n}\n{f(lx)} x {f(ly)}\nh={int(l['h']*100)}"
                tx, ty, rot = cx + (0.55 if lx >= 3.0 else 0.0), cy + (0.55 if ly >= 2.5 else 0.0), 0
                if min(lx, ly) < 2.0:
                    txt = f"{n} {f(lx)}x{f(ly)} h={int(l['h']*100)}"
                    tx, ty = cx, cy + 0.12
                if l["lb"]:
                    txt = f"{n} LOSA BAJA\n{f(lx)} x {f(ly)}\nh={int(l['h']*100)}"
            if l.get("lab"):
                tx, ty = l["lab"]
            ax.text(tx, ty, txt, ha="center", va="center", fontsize=fs, color=col, weight="bold", rotation=rot,
                    alpha=alpha, zorder=z + 3, linespacing=1.05,
                    bbox=dict(fc="white", ec=col if h else "none", lw=0.6, pad=0.6, alpha=0.9 * alpha))


def dibujar_huecos(ax, huecos, alpha=1.0, z=9, fs=6):
    for n, r in huecos.items():
        x0, y0, x1, y1 = r
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="white", ec="#495057", lw=0.6, alpha=0.6 * alpha, zorder=z - 1))
        ax.plot([x0, x1], [y0, y1], color="#495057", lw=0.6, alpha=alpha, zorder=z)
        ax.plot([x0, x1], [y1, y0], color="#495057", lw=0.6, alpha=alpha, zorder=z)
        txt = {"escalera": "HUECO\nESCALERA", "patio": "PATIO\nINTERNO\n(vacío)", "doble altura": "DOBLE ALTURA\n(sin losa)",
               "tragaluz": "TRAGALUZ\n(vidrio)"}[n]
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 - (0.6 if n == "doble altura" else 0.0), txt, ha="center", va="center", fontsize=fs,
                color="#495057", weight="bold", alpha=alpha, zorder=z + 2,
                bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.9 * alpha))


# ------------------------------------------------------------------ cotas estructura
def cotas_estructura(ax, nivel, alpha=1.0, fs=6):
    kw = dict(alpha=alpha, fs=fs, color="#6a040f")
    if nivel == "E":
        cadena_x = [-1.2, 0, 3.8, 6.4, 9, 15, 16.5]
    else:
        cadena_x = [0, 3.8, 6.4, 9, 15, 15.8]
    A.cadena_x(ax, cadena_x, -0.15, -0.95, **kw)
    A.cota(ax, (0, -0.15), (15, -0.15), -1.75, "15,00", **kw)
    A.cadena_y(ax, [0, 3.2, 6.6, 10], -1.4 if nivel == "E" else -0.2, -0.75, **kw)
    A.cota(ax, (-1.4 if nivel == "E" else -0.2, 0), (-1.4 if nivel == "E" else -0.2, 10), -1.5, "10,00", **kw)
    # superiores interiores
    if nivel == "E":
        A.cadena_x(ax, [9, 10.2, 11.6, 15], 10.15, 0.55, **kw)
    else:
        A.cadena_x(ax, [9.0, 9.8, 10.6, 15.0], 10.15, 0.55, **kw)
    A.cadena_y(ax, [3.2, 4.8, 6.6], 15.0, 2.2 if nivel == "E" else 1.5, **kw) if False else None
    A.cadena_y(ax, [3.2, 4.8, 6.6], 6.4, 0.45, alpha=alpha, fs=fs * .9, color="#6a040f", ext=False)

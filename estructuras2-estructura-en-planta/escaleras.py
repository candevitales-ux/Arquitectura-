"""Láminas de TIPOS DE ESCALERA con su estructura (PB, primer piso, corte desarrollado y corte transversal).

Uso: python3 escaleras.py salida.pdf
Datos comunes: altura entre pisos 2,80 m -> 16 alzadas de 0,175 m ; pedada 0,28 m (2a + p = 0,63 m, Blondel).
"""
import math
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle, Polygon, Circle, Wedge, FancyArrowPatch

MM = 1 / 25.4
PW, PH = 420, 297
AZ = "#14213d"
RJ = "#e63946"
P_ = 0.28
A_ = 0.175
H = 2.80
VIGA_FC, VIGA_EC = "#a9cbe8", "#0b3c6f"
SEC_FC = "#ffd6a5"           # vigas apoyadas sobre vigas
TAB_FC, TAB_EC = "#c9c9c9", "#7f1d1d"
LE_C = "#d35400"             # losas de escalera
MURO = "#6c6c6c"


# ====================================================================== geometría
def R(x0, y0, x1, y1):
    return (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))


def tramo(origen, u, v, n, w, k0, p=P_):
    """n pedadas rectas. origen: esquina de arranque; u: sentido de marcha; v: ancho. k0: n° de la 1ra pedada."""
    o, u, v = np.array(origen, float), np.array(u, float), np.array(v, float)
    out = []
    for i in range(n):
        a = o + u * p * i
        out.append(dict(k=k0 + i, poly=[a, a + u * p, a + u * p + v * w, a + v * w]))
    return out


def compensados(piv, borde, angs, k0):
    """Pedadas compensadas: rayos desde el pivote 'piv' a ángulos 'angs' (grados), cortados por el rectángulo 'borde'."""
    x0, y0, x1, y1 = borde
    px, py = piv

    def hit(a):
        d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
        ts = []
        for (cx, ax_) in [(x0, 0), (x1, 0)]:
            if abs(d[0]) > 1e-9:
                t = (cx - px) / d[0]
                yy = py + t * d[1]
                if t > 0 and y0 - 1e-6 <= yy <= y1 + 1e-6:
                    ts.append(t)
        for cy in (y0, y1):
            if abs(d[1]) > 1e-9:
                t = (cy - py) / d[1]
                xx = px + t * d[0]
                if t > 0 and x0 - 1e-6 <= xx <= x1 + 1e-6:
                    ts.append(t)
        t = min(ts)
        return np.array([px, py]) + d * t

    esq = [np.array(c, float) for c in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]
    out = []
    for i in range(len(angs) - 1):
        a0, a1 = angs[i], angs[i + 1]
        pts = [np.array(piv, float), hit(a0)]
        for c in esq:
            ac = math.degrees(math.atan2(c[1] - py, c[0] - px))
            if a0 < ac < a1 and np.linalg.norm(c - np.array(piv)) > 1e-6:
                pts.append(c)
        pts.append(hit(a1))
        out.append(dict(k=k0 + i, poly=pts))
    return out


def helicoidal(c, r0, r1, a0, da, n, k0):
    out = []
    for i in range(n):
        a = a0 + da * i
        out.append(dict(k=k0 + i, wedge=(c, r0, r1, a, a + da)))
    return out


# ====================================================================== dibujo en planta
def _poly(ax, pts, **kw):
    ax.add_patch(Polygon(np.array(pts), closed=True, **kw))


def _rect(ax, r, **kw):
    ax.add_patch(Rectangle((r[0], r[1]), r[2] - r[0], r[3] - r[1], **kw))


def dibujar_escalones(ax, pedadas, piso, corte_k=7):
    for e in pedadas:
        arriba = piso == "PB" and e["k"] > corte_k
        ls = (0, (3, 2)) if arriba else "-"
        col = "#777" if arriba else "#222"
        lw = 0.45 if arriba else 0.6
        if "wedge" in e:
            (c, r0, r1, a, b) = e["wedge"]
            ax.add_patch(Wedge(c, r1, a, b, width=r1 - r0, fc="white" if not arriba else "none", ec=col, lw=lw, ls=ls, zorder=4))
            m = math.radians((a + b) / 2)
            rm = (r0 + r1) / 2 + 0.25
            pos = (c[0] + rm * math.cos(m), c[1] + rm * math.sin(m))
        else:
            _poly(ax, e["poly"], fc="white" if not arriba else "none", ec=col, lw=lw, ls=ls, zorder=4)
            pos = np.mean(np.array(e["poly"]), axis=0)
        if not arriba:
            ax.text(pos[0], pos[1], str(e["k"]), fontsize=3.6, ha="center", va="center", color="#555", zorder=5)


def dibujar_descansos(ax, descansos, piso, cota_txt=True):
    for (r, z, arriba) in descansos:
        oc = piso == "PB" and arriba
        _rect(ax, r, fc="#f4f1ea" if not oc else "none", ec="#777" if oc else "#222", lw=0.5,
              ls=(0, (3, 2)) if oc else "-", zorder=4)
        if cota_txt:
            ax.text((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, f"desc.\n+{z:.3f}".replace(".", ","), fontsize=4.2,
                    ha="center", va="center", color="#444" if not oc else "#999", zorder=5)


def linea_huella(ax, pts, piso, corte=None):
    pts = np.array(pts, float)
    if piso == "PB" and corte is not None:
        pts = pts[: corte + 1]
    ax.plot(pts[:, 0], pts[:, 1], color=RJ, lw=0.7, zorder=6)
    ax.add_patch(Circle(pts[0], 0.07, fc="white", ec=RJ, lw=0.7, zorder=7))
    ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle="-|>", mutation_scale=7, color=RJ, lw=0.7, zorder=7))
    t = "SUBE" if piso == "PB" else "BAJA"
    p0 = pts[0] if piso == "PB" else pts[-1]
    ax.text(p0[0], p0[1] - 0.22, t, fontsize=4.8, color=RJ, weight="bold", ha="center", va="top", zorder=8,
            bbox=dict(fc="white", ec="none", pad=0.3, alpha=0.8))


def linea_corte(ax, p1, p2):
    (x1, y1), (x2, y2) = p1, p2
    xm, ym = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = (x2 - x1), (y2 - y1)
    ax.plot([x1, xm - dx * .08, xm - dy * .12, xm + dy * .12, xm + dx * .08, x2],
            [y1, ym - dy * .08, ym + dx * .12, ym - dx * .12, ym + dy * .08, y2], color="#222", lw=0.6, zorder=6)


def viga(ax, r, nombre, tipo="frame", oculta=False, fs=4.4):
    fc = SEC_FC if tipo == "sec" else ("#ffe8a3" if tipo == "zanca" else VIGA_FC)
    ec = "#b45309" if tipo in ("sec", "zanca") else VIGA_EC
    _rect(ax, r, fc=fc if not oculta else "none", ec=ec, lw=0.6, ls=(0, (3, 1.5)) if oculta else "-",
          hatch="////" if tipo == "zanca" and not oculta else None, zorder=9 if not oculta else 3)
    if nombre:
        w, h = r[2] - r[0], r[3] - r[1]
        rot = 90 if h > w else 0
        ax.text((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, nombre, fontsize=fs, rotation=rot, ha="center", va="center",
                color=ec, weight="bold", zorder=10, bbox=dict(fc="white", ec="none", pad=0.2, alpha=0.85))


def tabique(ax, r, nombre, fs=4.4):
    _rect(ax, r, fc=TAB_FC, ec=TAB_EC, lw=0.8, hatch="\\\\\\\\", zorder=8)
    w, h = r[2] - r[0], r[3] - r[1]
    rot = 90 if h > w else 0
    ax.text((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, nombre, fontsize=fs, rotation=rot, ha="center", va="center",
            color=TAB_EC, weight="bold", zorder=10, bbox=dict(fc="white", ec="none", pad=0.2, alpha=0.85))


def columna(ax, x, y, nombre, s=0.22, fs=4.6, redonda=False):
    if redonda:
        ax.add_patch(Circle((x, y), s / 2, fc="black", zorder=11))
    else:
        _rect(ax, (x - s / 2, y - s / 2, x + s / 2, y + s / 2), fc="black", ec="black", zorder=11)
    ax.text(x + s / 2 + 0.05, y + s / 2 + 0.03, nombre, fontsize=fs, weight="bold", zorder=12,
            bbox=dict(fc="white", ec="none", pad=0.2, alpha=0.8))


def muro(ax, r):
    _rect(ax, r, fc=MURO, ec="none", zorder=7)


def cota(ax, p1, p2, off, txt=None, fs=4.3, color="#1d3557"):
    (x1, y1), (x2, y2) = p1, p2
    hz = abs(y1 - y2) < 1e-9
    if txt is None:
        txt = f"{abs((x2 - x1) if hz else (y2 - y1)):.2f}".replace(".", ",")
    tk = 0.06
    if hz:
        yl = y1 + off
        ax.plot([x1, x2], [yl, yl], color=color, lw=0.35)
        for x in (x1, x2):
            ax.plot([x, x], [y1, yl], color=color, lw=0.25)
            ax.plot([x - tk, x + tk], [yl - tk, yl + tk], color=color, lw=0.7)
        ax.text((x1 + x2) / 2, yl + 0.04, txt, fontsize=fs, ha="center", va="bottom", color=color)
    else:
        xl = x1 + off
        ax.plot([xl, xl], [y1, y2], color=color, lw=0.35)
        for y in (y1, y2):
            ax.plot([x1, xl], [y, y], color=color, lw=0.25)
            ax.plot([xl - tk, xl + tk], [y - tk, y + tk], color=color, lw=0.7)
        ax.text(xl - 0.04, (y1 + y2) / 2, txt, fontsize=fs, ha="right", va="center", rotation=90, color=color)


def flecha_losa(ax, p1, p2, txt, doble=True, color=AZ, fs=4.6, cruz=None):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="<|-|>" if doble else "-|>", mutation_scale=6, color=color, lw=0.7, zorder=13))
    if cruz:
        ax.add_patch(FancyArrowPatch(cruz[0], cruz[1], arrowstyle="<|-|>", mutation_scale=6, color=color, lw=0.7, zorder=13))
    m = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2)
    ax.text(m[0], m[1] + 0.13, txt, fontsize=fs, color=color, weight="bold", ha="center", va="bottom", zorder=14,
            bbox=dict(fc="white", ec="none", pad=0.25, alpha=0.85))


# ====================================================================== corte desarrollado
def perfil(segs, s0=0.0):
    """segs: ('t', n) pedadas, ('d', L) descanso. Devuelve nodos del perfil superior y tramos (para la losa)."""
    pts = [(s0, 0.0)]
    s, z = s0, 0.0
    partes = []
    for tipo, val in segs:
        if tipo == "t":
            ini = (s, z)
            for _ in range(val):
                z += A_
                pts.append((s, z))
                s += P_
                pts.append((s, z))
            partes.append(("t", ini, (s, z + A_)))
        else:
            z += A_
            pts.append((s, z))
            ini = (s, z)
            s += val
            pts.append((s, z))
            partes.append(("d", ini, (s, z)))
    z += A_
    pts.append((s, z))
    return pts, partes, s


def dibujar_corte(ax, c):
    segs = c["segs"]
    pts, partes, s_fin = perfil(segs, c.get("s0", 0.0))
    h = c.get("h", 0.15)
    smin, smax = c["lim"]
    # terreno / contrapiso PB
    _rect(ax, (smin, -0.30, smax, 0.0), fc="#e9e9e9", ec="#555", lw=0.4, hatch="////", zorder=1)
    # fundación
    for (s, nombre) in c.get("vf", []):
        _rect(ax, (s - 0.2, -0.55, s + 0.2, 0.0), fc="#bdbdbd", ec="#333", lw=0.5, zorder=3)
        ax.text(s, -0.62, nombre, fontsize=4.6, ha="center", va="top", weight="bold", color=VIGA_EC)
    # tabiques en vista (fondo)
    for (s0, s1, z1, nombre) in c.get("tab_fondo", []):
        _rect(ax, (s0, 0, s1, z1), fc="#f3f3f3", ec="#c9a0a0", lw=0.4, zorder=0.5)
        ax.text((s0 + s1) / 2, z1 - 0.18, nombre + " (en vista)", fontsize=4.4, ha="center", color=TAB_EC, weight="bold", zorder=2)
    # escalera
    tipo = c.get("tipo", "losa")
    top = list(pts)
    if tipo in ("losa", "zanca", "zancas"):
        bajo = []
        for (t, a, b) in partes:
            if t == "t":
                ang = math.atan2(b[1] - a[1], b[0] - a[0])
                hv = h / math.cos(ang)
                bajo += [(a[0], a[1] - hv + (0 if not bajo else 0)), (b[0], b[1] - A_ - hv + A_ * 0)]
            else:
                bajo += [(a[0], a[1] - h), (b[0], b[1] - h)]
        # ajuste: arranque en el piso y llegada a la losa
        poly = top + [(s_fin, pts[-1][1] - h)] + bajo[::-1][:-1] + [(pts[0][0], 0.0)]
        _poly(ax, poly, fc="#d9d9d9", ec="#222", lw=0.6, zorder=4)
        if tipo in ("zanca", "zancas"):
            bajo2 = [(x, y - 0.22) for (x, y) in bajo]
            _poly(ax, bajo + bajo2[::-1], fc="#ffe8a3", ec="#b45309", lw=0.6, hatch="////", zorder=3.5)
            m = bajo2[len(bajo2) // 2]
            ax.text(m[0] + 0.2, m[1] - 0.08, c.get("zanca_txt", "zanca"), fontsize=4.8, color="#b45309", weight="bold", va="top")
    elif tipo in ("mensula", "helicoidal"):
        for i in range(1, len(pts) - 1, 2):
            (sa, za), (sb, zb) = pts[i], pts[i + 1]
            if abs(zb - za) < 1e-9 and sb - sa < 0.5:
                _rect(ax, (sa, za - 0.10, sb + 0.02, za), fc="#d9d9d9", ec="#222", lw=0.5, zorder=4)
                ax.plot([sb + 0.02, sb + 0.02], [za - 0.10, za], color="#222", lw=0.5, zorder=4)
            elif abs(zb - za) < 1e-9:
                _rect(ax, (sa, za - 0.15, sb, za), fc="#d9d9d9", ec="#222", lw=0.5, zorder=4)
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color="#222", lw=0.4, zorder=4)
    # losas de entrepiso
    for (s0, s1) in c.get("losas", []):
        _rect(ax, (s0, H - 0.15, s1, H), fc="#d9d9d9", ec="#222", lw=0.6, zorder=4)
        _rect(ax, (s0, H, s1, H + 0.05), fc="#f1f1f1", ec="#888", lw=0.3, zorder=4)
    # vigas cortadas
    for (s, nombre, hb) in c.get("vigas", []):
        _rect(ax, (s - 0.1, H - hb, s + 0.1, H), fc=VIGA_FC, ec=VIGA_EC, lw=0.6, zorder=6)
        ax.text(s, H - hb - 0.06, nombre, fontsize=4.6, ha="center", va="top", color=VIGA_EC, weight="bold", zorder=7)
    for (s, z, nombre, hb) in c.get("vigas_desc", []):
        _rect(ax, (s - 0.1, z - hb, s + 0.1, z), fc=VIGA_FC, ec=VIGA_EC, lw=0.6, zorder=6)
        ax.text(s, z - hb - 0.06, nombre, fontsize=4.6, ha="center", va="top", color=VIGA_EC, weight="bold", zorder=7)
    # tabiques cortados
    for (s, z1, nombre, e) in c.get("tab_corte", []):
        _rect(ax, (s - e / 2, 0, s + e / 2, z1), fc=TAB_FC, ec=TAB_EC, lw=0.7, hatch="\\\\\\", zorder=5)
        ax.text(s + e / 2 + 0.04, z1 * 0.35, nombre, fontsize=4.6, color=TAB_EC, weight="bold", zorder=7, rotation=90, va="center")
    # columnas en vista
    for (s, nombre, z1) in c.get("cols", []):
        _rect(ax, (s - 0.1, 0, s + 0.1, z1), fc="#cfcfcf", ec="#333", lw=0.5, zorder=2)
        ax.text(s, z1 * 0.5, nombre, fontsize=4.6, rotation=90, ha="center", va="center", weight="bold", zorder=3,
                bbox=dict(fc="white", ec="none", pad=0.2, alpha=0.8))
    # notas
    for (s, z, txt) in c.get("notas", []):
        ax.text(s, z, txt, fontsize=4.6, color=LE_C, weight="bold", ha="center", va="center", zorder=9,
                bbox=dict(fc="white", ec=LE_C, lw=0.4, pad=0.8))
    # niveles
    for (s, z, t) in [(smin + 0.25, 0.0, "±0,00"), (smax - 0.45, H, "+2,80")]:
        _poly(ax, [(s, z), (s - .07, z + .13), (s + .07, z + .13)], fc="white", ec=RJ, lw=.5, zorder=9)
        ax.text(s + .1, z + .07, t, fontsize=4.4, color=RJ, va="center", zorder=9)
    # cota de altura
    cota(ax, (smax - 0.05, 0), (smax - 0.05, H), 0.25, "2,80 = 16 x 0,175")
    ax.set_xlim(smin - 0.1, smax + 0.5)
    ax.set_ylim(-0.75, H + 0.45)
    ax.set_aspect("equal")
    ax.axis("off")


def dibujar_transversal(ax, tipo):
    """Corte transversal esquemático de un tramo."""
    ax.set_aspect("equal")
    ax.axis("off")
    g = "#d9d9d9"
    if tipo == "losa":
        _rect(ax, (-0.15, -0.6, 0.0, 0.8), fc=MURO, ec="none")
        _rect(ax, (1.0, -0.6, 1.15, 0.8), fc=MURO, ec="none")
        _rect(ax, (0.0, 0.0, 1.0, 0.17), fc=g, ec="#222", lw=0.6)
        _rect(ax, (0.0, 0.17, 1.0, 0.345), fc="#efefef", ec="#222", lw=0.4)
        ax.text(0.5, -0.12, "losa rampa: trabaja en el sentido de la marcha\n(no apoya en los muros laterales)", fontsize=4.4, ha="center", va="top")
    elif tipo == "mensula":
        _rect(ax, (-0.2, -0.6, 0.0, 0.9), fc=TAB_FC, ec=TAB_EC, lw=0.7, hatch="\\\\\\")
        _poly(ax, [(0, 0.175), (1.0, 0.175), (1.0, 0.09), (0, 0.0)], fc=g, ec="#222", lw=0.6)
        ax.plot([0.0, 0.95], [0.15, 0.15], color=RJ, lw=1.0)
        ax.plot([-0.15, 0.0], [0.15, 0.15], color=RJ, lw=1.0)
        ax.text(0.5, 0.26, "armadura principal ARRIBA", fontsize=4.4, color=RJ, ha="center")
        ax.text(-0.1, -0.68, "tabique H°A°", fontsize=4.4, color=TAB_EC, ha="center", va="top")
        ax.text(0.55, -0.12, "escalón en ménsula (voladizo 1,00 m)", fontsize=4.4, ha="center", va="top")
    elif tipo == "zanca_central":
        _rect(ax, (0.4, -0.45, 0.6, 0.0), fc="#ffe8a3", ec="#b45309", lw=0.6, hatch="////")
        _poly(ax, [(0, 0.12), (1.0, 0.12), (1.0, 0.07), (0.6, 0.0), (0.4, 0.0), (0.0, 0.07)], fc=g, ec="#222", lw=0.6)
        ax.plot([0.03, 0.97], [0.10, 0.10], color=RJ, lw=1.0)
        ax.text(0.5, -0.55, "zanca central 20x45\n(viga inclinada)", fontsize=4.4, color="#b45309", ha="center", va="top")
        ax.text(0.5, 0.22, "escalones en voladizo a ambos lados", fontsize=4.4, ha="center")
    elif tipo == "zancas_lat":
        for x in (0.0, 0.85):
            _rect(ax, (x, -0.30, x + 0.15, 0.12), fc="#ffe8a3", ec="#b45309", lw=0.6, hatch="////")
        _rect(ax, (0.15, 0.04, 0.85, 0.12), fc=g, ec="#222", lw=0.6)
        ax.plot([0.17, 0.83], [0.055, 0.055], color=RJ, lw=1.0)
        ax.text(0.5, -0.4, "2 zancas 15x40 + losetas h=8\n(trabajan de zanca a zanca)", fontsize=4.4, color="#b45309", ha="center", va="top")
    elif tipo == "tabique_central":
        _rect(ax, (1.0, -0.6, 1.2, 0.9), fc=TAB_FC, ec=TAB_EC, lw=0.7, hatch="\\\\\\")
        _poly(ax, [(0, 0.12), (1.0, 0.12), (1.0, 0.0), (0, 0.06)], fc=g, ec="#222", lw=0.6)
        _poly(ax, [(1.2, 0.47), (2.2, 0.47), (2.2, 0.41), (1.2, 0.35)], fc=g, ec="#222", lw=0.6)
        ax.plot([0.03, 1.15], [0.10, 0.10], color=RJ, lw=1.0)
        ax.plot([1.05, 2.17], [0.45, 0.45], color=RJ, lw=1.0)
        ax.text(1.1, -0.68, "tabique central H°A° e=20", fontsize=4.4, color=TAB_EC, ha="center", va="top")
        ax.text(1.1, 0.62, "tramo 2 (vuelta)", fontsize=4.4, ha="center")
        ax.text(0.5, 0.2, "tramo 1 (ida)", fontsize=4.4, ha="center")
    elif tipo == "helicoidal":
        _rect(ax, (-0.11, -0.6, 0.11, 0.9), fc="#9e9e9e", ec="#222", lw=0.6)
        _poly(ax, [(0.11, 0.175), (1.0, 0.175), (1.0, 0.10), (0.11, 0.03)], fc=g, ec="#222", lw=0.6)
        ax.plot([-0.05, 0.95], [0.15, 0.15], color=RJ, lw=1.0)
        ax.text(0.0, -0.68, "columna central\nØ 25 (núcleo)", fontsize=4.4, ha="center", va="top")
        ax.text(0.55, 0.26, "escalón en ménsula desde el núcleo", fontsize=4.4, ha="center")
    elif tipo == "alabeada":
        _rect(ax, (-0.2, -0.6, 0.0, 0.9), fc=TAB_FC, ec=TAB_EC, lw=0.7, hatch="\\\\\\")
        _poly(ax, [(0, 0.15), (1.0, 0.05), (1.0, -0.12), (0, -0.02)], fc=g, ec="#222", lw=0.6)
        ax.text(0.5, -0.3, "en el giro la losa se alabea\ny apoya en el tabique exterior", fontsize=4.4, ha="center", va="top")
        ax.text(-0.1, -0.68, "tabique en L", fontsize=4.4, color=TAB_EC, ha="center", va="top")
    ax.set_xlim(-0.5, 2.4 if tipo == "tabique_central" else 1.5)
    ax.set_ylim(-1.0, 1.0)


# ====================================================================== casos
def caso_recta(variante):
    """Escalera recta de un tramo (15 pedadas). Variantes: losa, mensula, zanca_central, zancas_lat."""
    X0, X1, Y0, Y1 = 0.0, 4.7, 0.0, 2.7
    s0 = 0.4
    ped = tramo((s0, 0.1), (1, 0), (0, 1), 15, 1.0, 1)
    hueco = R(1.24, 0.1, 4.6, 1.1)
    c = dict(lim_x=(-0.75, 5.45), lim_y=(-0.85, 3.3), pedadas=ped, descansos=[],
             huella=[(s0, 0.6), (4.6, 0.6), (5.0, 0.6)], corte_k=7, corte_linea=((s0 + 7 * P_ + .14, 0.05), (s0 + 7 * P_ + .14, 1.15)),
             hueco=[hueco], frame=R(X0, Y0, X1, Y1), muros=[], tabiques=[], cols=[], vigas=[], ocultas_pb=[], ocultas_1p=[],
             losas=[], les=[], cotas=[])
    c["cotas"] = [((s0, Y1 + 0.1), (4.6, Y1 + 0.1), 0.35, "15 pedadas x 0,28 = 4,20"), ((X0, Y0 - 0.1), (X1, Y0 - 0.1), -0.45, None),
                  ((X0 - 0.1, Y0), (X0 - 0.1, Y1), -0.35, None), ((4.6, 0.1), (4.6, 1.1), 0.25, "1,00")]
    c["muros"] = [R(X0, Y0 - 0.1, X1, Y0 + 0.1), R(X0, Y1 - 0.1, X1, Y1 + 0.1)]
    c["cols"] = [(X0, Y0, "C1"), (X1, Y0, "C2"), (X0, Y1, "C3"), (X1, Y1, "C4")]
    c["vigas"] = [(R(X0, Y0 - 0.1, X1, Y0 + 0.1), "V1 20x40", "frame"), (R(X0, Y1 - 0.1, X1, Y1 + 0.1), "V2 20x40", "frame"),
                  (R(X0 - 0.1, Y0, X0 + 0.1, Y1), "V3", "frame"), (R(X1 - 0.1, Y0, X1 + 0.1, Y1), "V4 llegada", "frame"),
                  (R(1.14, Y0, 1.34 - 0.1, Y1), "V5", "sec"), (R(1.24, 1.1, X1, 1.25), "V6 15x30", "sec")]
    c["losas"] = [((0.12, 1.4), (1.04, 1.4), "L1", "x"), ((1.6, 1.9), (4.4, 1.9), "L2", "x", ((3.0, 1.35), (3.0, 2.5)))]
    c["vf"] = [(s0, "VF (viga de fundación)")]
    c["corte"] = dict(segs=[("t", 15)], s0=s0, lim=(-0.6, 5.3), losas=[(-0.6, 1.24), (4.6, 5.3)],
                      vigas=[(1.14, "V5", 0.30), (4.7, "V4", 0.40)], vf=[(s0, "VF")])
    if variante == "losa":
        c.update(nombre="1 · Recta de un tramo · LOSA RAMPA", trans="losa",
                 texto=["Un solo tramo de 15 pedadas que vence 2,80 m.",
                        "Estructura: LE1 = losa rampa (losa inclinada) simplemente apoyada:",
                        "· abajo en la viga de fundación VF del arranque,",
                        "· arriba en la viga de llegada V4 (borde del hueco).",
                        "Trabaja en el sentido de la marcha: luz horizontal 4,20 m.",
                        "Predim.: h ≈ L/25 = 4,20/25 ≈ 0,17 m (losa de escalera h=17).",
                        "Hueco: V5 y V6 apoyan sobre V1, V2 y V4 (viga sobre viga);",
                        "las columnas quedan en el marco 4,70 x 2,70 (≥ 2,50).",
                        "El hueco empieza a 0,84 m del arranque: altura libre ≥ 2,00 m."],
                 les=[((s0 + 0.15, 0.6), (4.45, 0.6), "LE1 h=17 (losa rampa)")])
        c["corte"].update(tipo="losa", notas=[(2.3, 2.15, "LE1 losa rampa h=17")])
    elif variante == "mensula":
        c.update(nombre="6 · Recta con escalones en MÉNSULA (voladizo) desde TABIQUE", trans="mensula")
        c["muros"] = [R(X0, Y1 - 0.1, X1, Y1 + 0.1)]
        c["tabiques"] = [(R(X0, Y0 - 0.1, X1, Y0 + 0.1), "T1 tabique H°A° e=20")]
        c["cols"] = [(X0, Y1, "C1"), (X1, Y1, "C2")]
        c["vigas"] = [(R(X0, Y1 - 0.1, X1, Y1 + 0.1), "V1 20x40", "frame"), (R(X0 - 0.1, Y0, X0 + 0.1, Y1), "V2", "frame"),
                      (R(X1 - 0.1, Y0, X1 + 0.1, Y1), "V3 llegada", "frame"),
                      (R(1.14, Y0, 1.24, Y1), "V4", "sec"), (R(1.24, 1.1, X1, 1.25), "V5 15x30", "sec")]
        c["texto"] = ["Escalera 'flotante': cada escalón es una ménsula de 1,00 m",
                      "empotrada en el tabique de hormigón armado T1 (e = 20 cm).",
                      "El tabique nace en la fundación y llega al entrepiso:",
                      "reemplaza a la viga V1 y a las columnas de ese lado.",
                      "Armadura principal ARRIBA (momento negativo del voladizo),",
                      "anclada dentro del tabique.",
                      "Lado libre: sólo baranda; no hay zanca ni losa.",
                      "Predim.: escalón macizo, h en el empotramiento ≈ L/10 = 10 cm",
                      "+ alzada. V2 y V3 apoyan en T1 y en C1, C2."]
        c["les"] = [((s0 + 0.15, 0.95), (4.45, 0.95), "escalones en ménsula desde T1")]
        c["corte"].update(tipo="mensula", tab_fondo=[(s0 - 0.2, 4.8, H, "T1 tabique")], vf=[(s0 + 2.0, "fundación corrida de T1")])
    elif variante == "zanca_central":
        c.update(nombre="7 · Recta con ZANCA CENTRAL (viga inclinada) y escalones en voladizo", trans="zanca_central")
        c["texto"] = ["Una sola viga inclinada (zanca) bajo el eje del tramo.",
                      "Cada escalón es una ménsula de 0,50 m a cada lado de la zanca.",
                      "La zanca VZ (20x45) apoya abajo en la VF y arriba en V4.",
                      "Luz inclinada ≈ 4,55 m ; predim. h ≈ L/10 = 0,45 m.",
                      "Sin apoyos laterales: los muros quedan libres.",
                      "Muy usada en escaleras de diseño (aspecto liviano).",
                      "El resto del hueco se resuelve igual que en el caso 1:",
                      "V5 y V6 apoyan sobre otras vigas."]
        c["ocultas_pb"] = [(R(s0, 0.5, 4.6, 0.7), "VZ zanca central 20x45 (debajo)", "zanca")]
        c["ocultas_1p"] = [(R(s0, 0.5, 4.6, 0.7), "VZ zanca central 20x45", "zanca")]
        c["corte"].update(tipo="zanca", zanca_txt="VZ zanca central 20x45", h=0.10)
    elif variante == "zancas_lat":
        c.update(nombre="8 · Recta con DOS ZANCAS LATERALES y losetas", trans="zancas_lat")
        c["texto"] = ["Dos vigas inclinadas (zancas) en los bordes del tramo.",
                      "Las pedadas son losetas (h = 8 cm) que apoyan de zanca",
                      "a zanca: trabajan en sentido TRANSVERSAL (luz 0,70-1,00 m).",
                      "VZ1 y VZ2 (15x40) apoyan en la VF y en la viga de llegada V4.",
                      "Las zancas pueden quedar a la vista (escalera abierta)",
                      "o dentro del muro. Sirve también para escaleras metálicas.",
                      "Hueco: V5 y V6 apoyadas sobre vigas."]
        zz = [(R(s0, 0.1, 4.6, 0.25), "VZ1 15x40", "zanca"), (R(s0, 0.95, 4.6, 1.1), "VZ2 15x40", "zanca")]
        c["ocultas_pb"] = zz
        c["ocultas_1p"] = zz
        c["corte"].update(tipo="zancas", zanca_txt="VZ1 / VZ2 zancas 15x40 (en vista)", h=0.08)
    return c


def caso_recta_desc():
    X0, X1, Y0, Y1 = 0.0, 5.42, 0.0, 2.7
    s0 = 0.4
    ped = tramo((s0, 0.1), (1, 0), (0, 1), 7, 1.0, 1) + tramo((3.36, 0.1), (1, 0), (0, 1), 7, 1.0, 9)
    desc = [(R(2.36, 0.1, 3.36, 1.1), 1.40, True)]
    c = dict(nombre="2 · Recta con DESCANSO intermedio (dos tramos en línea)", trans="losa",
             lim_x=(-0.75, 6.15), lim_y=(-0.85, 3.3), pedadas=ped, descansos=desc,
             huella=[(s0, 0.6), (5.32, 0.6), (5.7, 0.6)], corte_k=7, corte_linea=((s0 + 7 * P_ - 0.05, 0.05), (s0 + 7 * P_ + .25, 1.15)),
             hueco=[R(1.24, 0.1, 5.32, 1.1)], frame=R(X0, Y0, X1, Y1),
             muros=[R(X0, Y0 - 0.1, X1, Y0 + 0.1), R(X0, Y1 - 0.1, X1, Y1 + 0.1)],
             tabiques=[(R(3.36, 0.1, 3.51, 1.1), "T1")],
             cols=[(X0, Y0, "C1"), (X1, Y0, "C2"), (X0, Y1, "C3"), (X1, Y1, "C4")],
             vigas=[(R(X0, Y0 - 0.1, X1, Y0 + 0.1), "V1 20x45", "frame"), (R(X0, Y1 - 0.1, X1, Y1 + 0.1), "V2 20x45", "frame"),
                    (R(X0 - 0.1, Y0, X0 + 0.1, Y1), "V3", "frame"), (R(X1 - 0.1, Y0, X1 + 0.1, Y1), "V4 llegada", "frame"),
                    (R(1.14, Y0, 1.24, Y1), "V5", "sec"), (R(1.24, 1.1, X1, 1.25), "V6 15x30", "sec")],
             ocultas_pb=[], ocultas_1p=[],
             losas=[((0.12, 1.4), (1.04, 1.4), "L1", "x"), ((1.6, 1.9), (5.1, 1.9), "L2", "x", ((3.3, 1.35), (3.3, 2.5)))],
             les=[((s0 + 0.15, 0.45), (2.3, 0.45), "LE1 h=12"), ((3.4, 0.45), (5.2, 0.45), "LE2 h=12")],
             cotas=[((s0, Y1 + 0.1), (2.36, Y1 + 0.1), 0.35, "7 x 0,28 = 1,96"), ((2.36, Y1 + 0.1), (3.36, Y1 + 0.1), 0.35, "1,00"),
                    ((3.36, Y1 + 0.1), (5.32, Y1 + 0.1), 0.35, "7 x 0,28 = 1,96"),
                    ((X0, Y0 - 0.1), (X1, Y0 - 0.1), -0.45, None), ((X0 - 0.1, Y0), (X0 - 0.1, Y1), -0.35, None)],
             texto=["Dos tramos de 7 pedadas con un descanso de 1,00 m a +1,40.",
                    "Una losa rampa de punta a punta tendría 5,30 m de luz (h≈22).",
                    "Solución: un TABIQUE T1 de H°A° bajo el borde del descanso",
                    "(e = 15, de fundación a +1,40). Debajo del descanso no se",
                    "circula, así que el tabique no molesta (puede ser un placard).",
                    "LE1 = tramo 1 + descanso (losa quebrada): VF → T1.",
                    "LE2 = tramo 2: T1 → V4 (llegada). Luces ≈ 2,40 m → h = 12.",
                    "Alternativa: viga de descanso entre columnas, pero quedarían",
                    "a menos de 2,50 m de C2/C4 → se elige el tabique."])
    c["corte"] = dict(segs=[("t", 7), ("d", 1.0), ("t", 7)], s0=s0, lim=(-0.6, 6.0), losas=[(-0.6, 1.24), (5.32, 6.0)],
                      vigas=[(1.14, "V5", 0.30), (5.42, "V4", 0.45)], vf=[(s0, "VF")], h=0.12, tipo="losa",
                      tab_corte=[(3.43, 1.40 - 0.12, "T1", 0.15)], notas=[(1.2, 1.7, "LE1"), (4.4, 2.2, "LE2")])
    return c


def caso_L(compensada=False):
    X0, X1, Y0, Y1 = 0.0, 3.74, 0.0, 2.88
    s0 = 0.4
    if not compensada:
        ped = tramo((s0, 0.1), (1, 0), (0, 1), 8, 1.0, 1) + tramo((2.64, 1.1), (0, 1), (1, 0), 6, 1.0, 10)
        desc = [(R(2.64, 0.1, 3.64, 1.1), 1.575, True)]
        huella = [(s0, 0.6), (3.14, 0.6), (3.14, 2.78), (3.14, 3.1)]
        hueco = R(1.24, 0.1, 3.64, 2.78)
        X1b = 3.74
    else:
        X1, X1b = 3.18, 3.18
        ped = (tramo((s0, 0.1), (1, 0), (0, 1), 6, 1.0, 1)
               + compensados((2.08, 1.1), (2.08, 0.1, 3.08, 1.1), [-90, -60, -30, 0], 7)
               + tramo((2.08, 1.1), (0, 1), (1, 0), 6, 1.0, 10))
        desc = []
        huella = [(s0, 0.6), (2.08, 0.6), (2.45, 0.73), (2.58, 1.1), (2.58, 2.78), (2.58, 3.1)]
        hueco = R(1.24, 0.1, 3.08, 2.78)
    c = dict(lim_x=(-0.75, X1 + 0.75), lim_y=(-0.85, Y1 + 0.75), pedadas=ped, descansos=desc, huella=huella,
             corte_k=7, corte_linea=((s0 + 7 * P_ - 0.1, 0.05), (s0 + 7 * P_ + .2, 1.15)),
             hueco=[hueco], frame=R(X0, Y0, X1, Y1), ocultas_pb=[], ocultas_1p=[])
    c["muros"] = [R(X0, Y1 - 0.1, X1, Y1 + 0.1), R(X0, Y0 - 0.1, 1.8, Y0 + 0.1)]
    c["tabiques"] = [(R(1.8, Y0 - 0.1, X1 + 0.1, Y0 + 0.1), "T1 H°A° e=20"), (R(X1 - 0.1, Y0, X1 + 0.1, 1.6), "T2")]
    c["cols"] = [(X0, Y0, "C1"), (X0, Y1, "C2"), (X1, Y1, "C3")]
    c["vigas"] = [(R(X0, Y0 - 0.1, 1.8, Y0 + 0.1), "V1", "frame"), (R(X0, Y1 - 0.1, X1, Y1 + 0.1), "V2 llegada 20x40", "frame"),
                  (R(X0 - 0.1, Y0, X0 + 0.1, Y1), "V3", "frame"), (R(X1 - 0.1, 1.6, X1 + 0.1, Y1), "V4", "frame"),
                  (R(1.14, Y0, 1.24, Y1), "V5", "sec")]
    c["losas"] = [((0.12, 1.4), (1.04, 1.4), "L1", "x")]
    c["cotas"] = [((X0, Y0 - 0.1), (X1, Y0 - 0.1), -0.45, None), ((X0 - 0.1, Y0), (X0 - 0.1, Y1), -0.35, None)]
    if not compensada:
        c.update(nombre="3 · En L (dos tramos a 90°) con descanso en la esquina", trans="losa",
                 texto=["Tramo 1: 8 pedadas ; descanso 1,00 x 1,00 a +1,575 ;",
                        "tramo 2: 6 pedadas a 90°.",
                        "El descanso está en la esquina de la caja: lo sostienen dos",
                        "TABIQUES de H°A° en L (T1 y T2) que nacen en la fundación.",
                        "El descanso LD apoya en 2 bordes (T1 y T2).",
                        "LE1: VF → descanso ; LE2: descanso → V2 (llegada).",
                        "Los tabiques reemplazan a la columna de la esquina y a la viga",
                        "en esos bordes (apoyo continuo).",
                        "El 'ojo' entre tramos queda vacío con baranda: V5 cierra el hueco",
                        "apoyada sobre V1 y V2 (viga sobre viga)."],
                 les=[((s0 + 0.15, 0.45), (2.55, 0.45), "LE1 h=12"), ((2.95, 1.2), (2.95, 2.7), "LE2")],
                 corte=dict(segs=[("t", 8), ("d", 1.0), ("t", 6)], s0=s0, lim=(-0.6, 5.6), losas=[(-0.6, 1.24), (4.92, 5.6)],
                            vigas=[(1.14, "V5", 0.30), (5.02, "V2", 0.40)], vf=[(s0, "VF")], h=0.12, tipo="losa",
                            tab_corte=[(3.4, 1.575 - 0.12, "T2", 0.2)], tab_fondo=[(2.64, 3.64, 1.45, "T1")],
                            notas=[(1.3, 1.9, "LE1"), (4.3, 2.3, "LE2")]))
        c["cotas"] += [((s0, Y1 + 0.1), (2.64, Y1 + 0.1), 0.35, "8 x 0,28 = 2,24"), ((2.64, Y1 + 0.1), (3.64, Y1 + 0.1), 0.35, "1,00"),
                       ((X1 + 0.1, 1.1), (X1 + 0.1, 2.78), 0.3, "6 x 0,28 = 1,68")]
    else:
        c.update(nombre="11 · COMPENSADA (en L, sin descanso, con escalones compensados)", trans="alabeada",
                 texto=["En el giro no hay descanso: 3 escalones compensados",
                        "(radiales desde el ángulo interior). Más compacta que la L.",
                        "En la línea de huella (a 0,50 m) la pedada sigue siendo",
                        "≈ 0,28 m; en el lado interior se achica.",
                        "Estructura: losa ALABEADA continua VF → V2, que en el giro",
                        "apoya sobre los tabiques T1 y T2 en L del lado exterior.",
                        "Sin el tabique, la losa en L de 4,9 m desarrollados",
                        "tendría que resolverse con una viga quebrada (zanca).",
                        "V5 cierra el hueco apoyada sobre V1 y V2."],
                 les=[((s0 + 0.15, 0.45), (2.0, 0.45), "LE1 losa alabeada h=14"), ((2.4, 1.2), (2.4, 2.7), "LE1")],
                 corte=dict(segs=[("t", 15)], s0=s0, lim=(-0.6, 5.3), losas=[(-0.6, 1.24), (4.6, 5.3)],
                            vigas=[(1.14, "V5", 0.30), (4.7, "V2", 0.40)], vf=[(s0, "VF")], h=0.14, tipo="losa",
                            tab_fondo=[(2.08, 3.0, 2.0, "T1/T2")], notas=[(2.6, 2.3, "LE1 alabeada")]))
        c["cotas"] += [((s0, Y1 + 0.1), (2.08, Y1 + 0.1), 0.35, "6 x 0,28 = 1,68"), ((2.08, Y1 + 0.1), (3.08, Y1 + 0.1), 0.35, "giro 1,00"),
                       ((X1 + 0.1, 1.1), (X1 + 0.1, 2.78), 0.3, "6 x 0,28 = 1,68")]
    return c


def caso_U(tab_central=False):
    X0, X1, Y0, Y1 = 0.3, 3.46, 0.0, 2.6
    s0 = 0.4
    ped = tramo((s0, 0.1), (1, 0), (0, 1), 7, 1.1, 1) + tramo((2.36, 1.4), (-1, 0), (0, 1), 7, 1.1, 9)
    desc = [(R(2.36, 0.1, 3.36, 2.5), 1.40, True)]
    c = dict(lim_x=(-0.9, 4.2), lim_y=(-0.85, 3.25), pedadas=ped, descansos=desc,
             huella=[(s0, 0.65), (2.86, 0.65), (2.86, 1.95), (0.4, 1.95), (0.0, 1.95)],
             corte_k=7, corte_linea=((s0 + 7 * P_ - 0.25, 0.05), (s0 + 7 * P_ - 0.05, 1.2)),
             hueco=[R(0.4, 0.1, 3.36, 2.5)], frame=R(X0, Y0, X1, Y1), ocultas_pb=[], ocultas_1p=[])
    c["muros"] = [R(-0.9, Y0 - 0.1, X1, Y0 + 0.1), R(-0.9, Y1 - 0.1, X1, Y1 + 0.1)]
    c["tabiques"] = [(R(X1 - 0.1, Y0 - 0.1, X1 + 0.1, Y1 + 0.1), "T1 tabique de fondo H°A° e=20")]
    c["cols"] = [(X0, Y0, "C1"), (X0, Y1, "C2")]
    c["vigas"] = [(R(X0, Y0 - 0.1, X1, Y0 + 0.1), "V1 20x40", "frame"), (R(X0, Y1 - 0.1, X1, Y1 + 0.1), "V2 20x40", "frame"),
                  (R(X0 - 0.1, Y0, X0 + 0.1, Y1), "V3 llegada", "frame")]
    c["losas"] = [((-0.8, 1.3), (0.15, 1.3), "L1", "x")]
    c["cotas"] = [((s0, Y1 + 0.1), (2.36, Y1 + 0.1), 0.35, "7 x 0,28 = 1,96"), ((2.36, Y1 + 0.1), (3.36, Y1 + 0.1), 0.35, "1,00"),
                  ((X0, Y0 - 0.1), (X1, Y0 - 0.1), -0.45, None), ((X1 + 0.15, Y0), (X1 + 0.15, Y1), 0.35, None),
                  ((X1 + 0.1, 0.1), (X1 + 0.1, 1.2), 0.15, "1,10"), ((X1 + 0.1, 1.4), (X1 + 0.1, 2.5), 0.15, "1,10")]
    corte = dict(segs=[("t", 7), ("d", 1.0), ("t", 7)], s0=s0, lim=(-0.6, 5.6), losas=[(-0.6, 0.4), (5.32, 5.6)],
                 vigas=[(5.42, "V3", 0.40)], vf=[(s0, "VF")], h=0.12)
    if not tab_central:
        c.update(nombre="4 · En U (ida y vuelta) con descanso y TABIQUE DE FONDO", trans="losa",
                 texto=["Dos tramos paralelos de 7 pedadas, ojo de 0,20 m y",
                        "descanso de 1,00 x 2,40 a +1,40.",
                        "El descanso apoya en el TABIQUE DE FONDO T1 (H°A°, e = 20),",
                        "que además reemplaza a las columnas de ese lado:",
                        "V1 y V2 apoyan en C1/C2 y en T1.",
                        "LE1 (tramo 1): VF → descanso.  LD: apoyada en T1.",
                        "LE2 (tramo 2): descanso → V3 (llegada).",
                        "Losa quebrada continua LE1 + LD + LE2, luces ≈ 2,4 m → h = 12.",
                        "Es la escalera de la vivienda del ejercicio anterior."],
                 les=[((s0 + 0.15, 0.4), (2.3, 0.4), "LE1 h=12"), ((2.3, 1.7), (0.5, 1.7), "LE2 h=12"),
                      ((2.6, 0.8), (3.25, 0.8), "LD")])
        corte.update(tipo="losa", tab_corte=[(3.46, 1.28, "T1", 0.2)], notas=[(1.2, 1.7, "LE1 + LD + LE2 (losa quebrada)")])
    else:
        c.update(nombre="5 · En U con TABIQUE CENTRAL: escalones en ménsula a ambos lados", trans="tabique_central",
                 texto=["En lugar del 'ojo' hay un TABIQUE CENTRAL T2 de H°A° (e = 20)",
                        "entre los dos tramos, de la fundación al entrepiso.",
                        "Cada escalón es una ménsula de 1,10 m empotrada en T2:",
                        "los del tramo 1 hacia un lado, los del tramo 2 hacia el otro.",
                        "El descanso apoya en T1 (fondo) y en el extremo de T2.",
                        "No hay losa rampa ni zancas; los muros laterales quedan libres.",
                        "Armadura principal arriba, anclada en el tabique.",
                        "Resulta muy rígida y ocupa el mismo lugar que el ojo."],
                 les=[((s0 + 0.15, 0.4), (2.3, 0.4), "ménsulas desde T2"), ((2.3, 2.15), (0.5, 2.15), "ménsulas desde T2")])
        c["tabiques"].append((R(0.4, 1.2, 2.36, 1.4), "T2 tabique central e=20"))
        corte.update(tipo="mensula", tab_fondo=[(s0, 2.36, H, "T2 tabique central")], tab_corte=[(3.46, 1.28, "T1", 0.2)])
    c["corte"] = corte
    return c


def caso_tres_tramos():
    s0 = 0.4
    ped = (tramo((s0, 0.1), (1, 0), (0, 1), 5, 0.9, 1) + tramo((1.8, 1.0), (0, 1), (1, 0), 4, 0.9, 7)
           + tramo((1.8, 2.12), (-1, 0), (0, 1), 4, 0.9, 12))
    desc = [(R(1.8, 0.1, 2.7, 1.0), 1.05, False), (R(1.8, 2.12, 2.7, 3.02), 1.925, True)]
    c = dict(nombre="10 · De TRES TRAMOS alrededor de un ojo · caja de TABIQUES (núcleo)", trans="losa",
             lim_x=(-0.9, 3.5), lim_y=(-0.85, 3.85), pedadas=ped, descansos=desc,
             huella=[(s0, 0.55), (2.25, 0.55), (2.25, 2.57), (0.68, 2.57), (0.3, 2.57)], corte_k=8,
             corte_linea=((1.82, 1.7), (2.72, 1.85)),
             hueco=[R(0.68, 0.1, 2.7, 3.02)], frame=R(0.58, 0.0, 2.8, 3.12), ocultas_pb=[], ocultas_1p=[],
             muros=[R(-0.9, -0.1, 0.58, 0.1), R(-0.9, 3.02, 0.58, 3.22)],
             tabiques=[(R(0.58, -0.1, 2.9, 0.1), "T1 H°A° e=20"), (R(2.7, -0.1, 2.9, 3.22), "T2 H°A° e=20"),
                       (R(0.58, 3.02, 2.9, 3.22), "T3 H°A° e=20")],
             cols=[], vigas=[(R(0.48, 0.1, 0.68, 3.02), "V1 llegada 20x40", "frame")],
             losas=[((-0.8, 1.5), (0.4, 1.5), "L1", "x")],
             les=[((s0 + 0.12, 0.38), (1.75, 0.38), "LE1"), ((2.05, 1.05), (2.05, 2.08), "LE2"), ((1.75, 2.85), (0.75, 2.85), "LE3")],
             cotas=[((s0, 3.32), (1.8, 3.32), 0.3, "5 x 0,28"), ((1.8, 3.32), (2.7, 3.32), 0.3, "0,90"),
                    ((3.0, 1.0), (3.0, 2.12), 0.25, "4 x 0,28"), ((3.0, 0.1), (3.0, 1.0), 0.25, "0,90"),
                    ((3.0, 2.12), (3.0, 3.02), 0.25, "0,90"), ((0.68, -0.2), (2.7, -0.2), -0.3, None)],
             texto=["Tres tramos (5 + 4 + 4 pedadas) y dos descansos en las",
                    "esquinas (+1,05 y +1,925) alrededor de un ojo central.",
                    "La caja está formada por 3 TABIQUES de H°A° (T1, T2, T3):",
                    "es un NÚCLEO rígido que además rigidiza el edificio.",
                    "Cada descanso apoya en DOS tabiques (esquina).",
                    "LE1: VF → desc. 1 ; LE2: desc. 1 → desc. 2 ; LE3: desc. 2 → V1.",
                    "Luces cortas (≈ 1,5 m) → h = 10.",
                    "No hacen falta columnas: V1 (llegada) apoya en T1 y T3.",
                    "Ojo con baranda en el primer piso."])
    c["corte"] = dict(segs=[("t", 5), ("d", 0.9), ("t", 4), ("d", 0.9), ("t", 4)], s0=s0, lim=(-0.6, 5.6),
                      losas=[(-0.6, 0.68), (5.12, 5.6)], vigas=[(5.22, "V1", 0.40)], vf=[(s0, "VF")], h=0.10, tipo="losa",
                      tab_corte=[(2.25, 1.05 - 0.10, "T2", 0.2), (4.27, 1.925 - 0.10, "T3", 0.2)],
                      notas=[(1.0, 1.4, "LE1"), (3.3, 2.15, "LE2"), (4.6, 2.75, "LE3")])
    return c


def caso_helicoidal():
    cx, cy = 1.35, 1.35
    ped = helicoidal((cx, cy), 0.125, 1.05, -90, 22.5, 15, 1)
    c = dict(nombre="9 · HELICOIDAL (caracol) con COLUMNA CENTRAL", trans="helicoidal",
             lim_x=(-0.8, 3.45), lim_y=(-0.85, 3.4), pedadas=ped, descansos=[], corte_k=7,
             huella=[(cx + 0.6 * math.cos(math.radians(a)), cy + 0.6 * math.sin(math.radians(a))) for a in np.arange(-90, 260, 11.25)],
             corte_linea=None, hueco=[], frame=R(0, 0, 2.7, 2.7), ocultas_pb=[], ocultas_1p=[],
             muros=[R(-0.1, -0.1, 2.8, 0.1)],
             tabiques=[], cols=[(0, 0, "C1"), (2.7, 0, "C2"), (0, 2.7, "C3"), (2.7, 2.7, "C4")],
             vigas=[(R(0, -0.1, 2.7, 0.1), "V1", "frame"), (R(0, 2.6, 2.7, 2.8), "V2", "frame"),
                    (R(-0.1, 0, 0.1, 2.7), "V3", "frame"), (R(2.6, 0, 2.8, 2.7), "V4", "frame")],
             losas=[], les=[], cotas=[((0, -0.1), (2.7, -0.1), -0.45, None), ((-0.1, 0), (-0.1, 2.7), -0.35, None),
                                       ((cx - 1.05, cy), (cx + 1.05, cy), 0.0, "Ø 2,10")],
             texto=["15 pedadas de 22,5° (337,5°) + llegada: ocupa sólo 2,10 m Ø.",
                    "Pedada en la línea de huella (r = 0,60): 0,24 m ;",
                    "altura libre bajo la llegada: 2,80 - 0,175 - 0,15 ≈ 2,45 m.",
                    "Estructura: COLUMNA CENTRAL (núcleo Ø 25) de H°A° que nace",
                    "en su propia base y llega al entrepiso (no es un apeo).",
                    "Cada escalón es una MÉNSULA de 0,90 m empotrada en la columna.",
                    "La plataforma de llegada es un voladizo desde V1/V3.",
                    "Hueco circular dentro de un marco de vigas 2,70 x 2,70",
                    "(columnas a 2,70 ≥ 2,50). Las esquinas son losas apoyadas en V1-V4."])
    c["helic"] = dict(c=(cx, cy), r=1.1)
    c["corte"] = dict(segs=[("t", 15)], s0=0.0, lim=(-0.6, 4.6), losas=[(-0.6, 0.0), (4.2, 4.6)], vigas=[], vf=[(0.0 + 2.1, "base de la columna")],
                      tipo="helicoidal", cols=[(2.1, "columna central Ø25 (en vista)", H)],
                      notas=[(1.0, 2.2, "corte desarrollado por la línea de huella")])
    return c


CASOS = [caso_recta("losa"), caso_recta_desc(), caso_L(), caso_U(), caso_U(True), caso_recta("mensula"),
         caso_recta("zanca_central"), caso_recta("zancas_lat"), caso_helicoidal(), caso_tres_tramos(), caso_L(True)]


# ====================================================================== plantas
def planta(ax, c, piso):
    x0, x1 = c["lim_x"]
    y0, y1 = c["lim_y"]
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_aspect("equal")
    ax.axis("off")
    if piso == "1P":
        # losa de entrepiso alrededor del hueco
        _rect(ax, (x0 + 0.05, y0 + 0.45, x1 - 0.05, y1 - 0.45), fc="#eef3f8", ec="none", zorder=0)
        for h in c["hueco"]:
            _rect(ax, h, fc="white", ec="#333", lw=0.7, zorder=1)
        if "helic" in c:
            ax.add_patch(Circle(c["helic"]["c"], c["helic"]["r"], fc="white", ec="#333", lw=0.7, zorder=1))
            cx, cy = c["helic"]["c"]
            ax.add_patch(Wedge((cx, cy), c["helic"]["r"] + 0.02, 247.5, 270, fc="#eef3f8", ec="#333", lw=0.6, zorder=2))
            ax.text(cx + 0.3, cy - 0.95, "llegada\n(voladizo)", fontsize=4, ha="center", zorder=12)
    dibujar_escalones(ax, c["pedadas"], piso, c["corte_k"])
    dibujar_descansos(ax, c["descansos"], piso)
    if "helic" in c:
        cx, cy = c["helic"]["c"]
        ax.add_patch(Circle((cx, cy), 0.125, fc="black", zorder=11))
        ax.text(cx + 0.17, cy + 0.12, "CN Ø25", fontsize=4.4, weight="bold", zorder=12, bbox=dict(fc="white", ec="none", pad=0.2))
        if piso == "PB":
            a = math.radians(-90 + 22.5 * 7.5)
            ax.plot([cx + 0.13 * math.cos(a), cx + 1.05 * math.cos(a)], [cy + 0.13 * math.sin(a), cy + 1.05 * math.sin(a)],
                    color="#222", lw=0.6, zorder=6)
    if c.get("corte_linea") and piso == "PB":
        linea_corte(ax, *c["corte_linea"])
    corte = None
    if piso == "PB":
        # recortar la línea de huella en la línea de corte
        corte = 1 if "helic" not in c else 15
        if "helic" in c:
            corte = 15
    pts = c["huella"]
    if piso == "PB" and "helic" not in c:
        linea_huella(ax, pts[:2] if len(pts) > 3 else pts[:2], piso)
    elif piso == "PB":
        linea_huella(ax, pts[:16], piso)
    else:
        linea_huella(ax, pts, piso)
    # muros
    for m in c["muros"]:
        muro(ax, m) if piso == "PB" else _rect(ax, m, fc="none", ec=MURO, lw=0.4, ls=(0, (2, 2)), zorder=2)
    # estructura
    for (r, n) in c["tabiques"]:
        tabique(ax, r, n)
    if piso == "1P":
        for (r, n, t) in c["vigas"]:
            viga(ax, r, n, t)
        for (r, n, t) in c["ocultas_1p"]:
            viga(ax, r, n, t, oculta=True)
        for item in c["losas"]:
            p1, p2, t = item[0], item[1], item[2]
            flecha_losa(ax, p1, p2, t, cruz=item[4] if len(item) > 4 else None)
        for (p1, p2, t) in c["les"]:
            flecha_losa(ax, p1, p2, t, color=LE_C, fs=4.4)
    else:
        for (r, n, t) in c["ocultas_pb"]:
            viga(ax, r, n, t, oculta=True)
        for (r, n, t) in c["vigas"]:
            _rect(ax, r, fc="none", ec=VIGA_EC, lw=0.35, ls=(0, (4, 2)), zorder=3)
    for (x, y, n) in c["cols"]:
        columna(ax, x, y, n)
    for (p1, p2, off, t) in c["cotas"]:
        cota(ax, p1, p2, off, t)
    # nivel
    if piso == "PB":
        ax.text(x0 + 0.1, y1 - 0.12, "NPT ±0,00 · corte a +1,20", fontsize=4.6, color=RJ, va="top")
    else:
        ax.text(x0 + 0.1, y1 - 0.12, "NPT +2,80 · estructura del entrepiso", fontsize=4.6, color=RJ, va="top")


# ====================================================================== láminas
def ax_mm(fig, x, y, w, h):
    return fig.add_axes([x / PW, y / PH, w / PW, h / PH])


def marco(fig, n, total, titulo, sub):
    ax = ax_mm(fig, 0, 0, PW, PH)
    ax.set_xlim(0, PW)
    ax.set_ylim(0, PH)
    ax.axis("off")
    ax.add_patch(Rectangle((10, 8), PW - 18, PH - 16, fc="none", ec="black", lw=1.0))
    x0, y0, w, h = PW - 128, 8, 120, 40
    ax.add_patch(Rectangle((x0, y0), w, h, fc="white", ec="black", lw=0.8))
    for yy in (y0 + 28, y0 + 18, y0 + 9):
        ax.plot([x0, x0 + w], [yy, yy], color="black", lw=0.5)
    ax.plot([x0 + 85, x0 + 85], [y0, y0 + 18], color="black", lw=0.5)
    ax.text(x0 + 3, y0 + 36, "UNIVERSIDAD NACIONAL DE MORENO", fontsize=7.5, weight="bold", va="center")
    ax.text(x0 + 3, y0 + 31, "Arquitectura · 4° año · ESTRUCTURAS 2", fontsize=6.5, va="center")
    ax.text(x0 + 3, y0 + 23, "TIPOS DE ESCALERA Y SU ESTRUCTURA", fontsize=7.2, weight="bold", va="center")
    ax.text(x0 + 3, y0 + 13.5, sub[:62], fontsize=5.8, va="center")
    ax.text(x0 + 3, y0 + 4.5, "Alumno/a: ____________________   Fecha: 12/2026", fontsize=5.8, va="center")
    ax.text(x0 + 102.5, y0 + 13.5, "Esc. 1:50", fontsize=6.5, ha="center", va="center")
    ax.text(x0 + 102.5, y0 + 4.5, f"Lámina {n}/{total}", fontsize=6.5, ha="center", va="center", weight="bold")
    ax.text(16, PH - 17, titulo, fontsize=13, weight="bold", color=AZ, va="center")
    return ax


def leyenda(fig, x, y, w=120, h=58):
    ax = ax_mm(fig, x, y, w, h)
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), w, h, fc="white", ec="#adb5bd", lw=0.6))
    ax.text(3, h - 4, "REFERENCIAS", fontsize=6.8, weight="bold", color=AZ, va="center")
    it = [("col", "Columna"), ("viga", "Viga apoyada en columnas / tabiques"), ("sec", "Viga apoyada sobre vigas"),
          ("zan", "Zanca (viga inclinada)"), ("tab", "Tabique de H°A° (apoyo continuo)"), ("muro", "Muro de mampostería"),
          ("le", "Losa de escalera: luz y sentido"), ("hl", "Línea de huella (sube / baja)"), ("oc", "Elemento oculto o sobre el corte")]
    yy = h - 10
    for k, t in it:
        x0 = 4
        if k == "col":
            ax.add_patch(Rectangle((x0 + 4, yy - 1.5), 3, 3, fc="black"))
        elif k == "viga":
            ax.add_patch(Rectangle((x0, yy - 1), 12, 2, fc=VIGA_FC, ec=VIGA_EC, lw=.6))
        elif k == "sec":
            ax.add_patch(Rectangle((x0, yy - 1), 12, 2, fc=SEC_FC, ec="#b45309", lw=.6))
        elif k == "zan":
            ax.add_patch(Rectangle((x0, yy - 1), 12, 2, fc="#ffe8a3", ec="#b45309", lw=.6, hatch="////"))
        elif k == "tab":
            ax.add_patch(Rectangle((x0, yy - 1.3), 12, 2.6, fc=TAB_FC, ec=TAB_EC, lw=.7, hatch="\\\\\\\\"))
        elif k == "muro":
            ax.add_patch(Rectangle((x0, yy - 1.3), 12, 2.6, fc=MURO, ec="none"))
        elif k == "le":
            ax.add_patch(FancyArrowPatch((x0, yy), (x0 + 12, yy), arrowstyle="<|-|>", mutation_scale=5, color=LE_C, lw=.7))
        elif k == "hl":
            ax.plot([x0, x0 + 12], [yy, yy], color=RJ, lw=.7)
            ax.add_patch(Circle((x0, yy), 0.8, fc="white", ec=RJ, lw=.6))
        elif k == "oc":
            ax.add_patch(Rectangle((x0, yy - 1), 12, 2, fc="none", ec="#555", lw=.5, ls=(0, (3, 2))))
        ax.text(20, yy, t, fontsize=5.6, va="center")
        yy -= 5.4


def lamina_caso(pdf, i, total, c):
    fig = plt.figure(figsize=(PW * MM, PH * MM))
    wxm = c["lim_x"][1] - c["lim_x"][0]
    wym = c["lim_y"][1] - c["lim_y"][0]
    esc = 25.0 if (2 * wxm * 25 + 8 <= 276 and (wym + H + 1.2) * 25 + 22 <= 254) else 20.0
    escala = "1:40" if esc == 25 else "1:50"
    m = marco(fig, i, total, c["nombre"], c["nombre"].split("·", 1)[1].strip())
    for t_ in m.texts:
        if t_.get_text().startswith("Esc."):
            t_.set_text(f"Esc. {escala}")
    wx, wy = wxm * esc, wym * esc
    ytop = 270
    for k, piso in enumerate(["PB", "1P"]):
        x = 14 + k * (wx + 8)
        ax = ax_mm(fig, x, ytop - wy, wx, wy)
        planta(ax, c, piso)
        t = ax_mm(fig, x, ytop + 1, wx, 6)
        t.axis("off")
        t.text(0, 0.5, "PLANTA BAJA" if piso == "PB" else "PRIMER PISO (estructura del entrepiso)", fontsize=8.5, weight="bold", color=AZ, va="center")
    # corte desarrollado
    cr = c["corte"]
    lx = (cr["lim"][1] - cr["lim"][0] + 0.6) * esc
    ly = (H + 1.2) * esc
    yc = ytop - wy - 12 - ly
    ax = ax_mm(fig, 14, yc, lx, ly)
    dibujar_corte(ax, cr)
    t = ax_mm(fig, 14, yc + ly + 1, lx, 6)
    t.axis("off")
    t.text(0, 0.5, "CORTE DESARROLLADO (por la línea de huella)", fontsize=8.5, weight="bold", color=AZ, va="center")
    # transversal
    xt = 14 + lx + 8
    wt = min(88, 286 - xt)
    ax2 = ax_mm(fig, xt, yc + 2, wt, wt * 0.85)
    dibujar_transversal(ax2, c["trans"])
    t = ax_mm(fig, xt, yc + 4 + wt * 0.85, wt, 6)
    t.axis("off")
    t.text(0, 0.5, "CORTE TRANSVERSAL (esquema)", fontsize=8, weight="bold", color=AZ, va="center")
    # texto
    tx = ax_mm(fig, 292, 112, 120, 160)
    tx.set_xlim(0, 120)
    tx.set_ylim(0, 160)
    tx.axis("off")
    tx.add_patch(Rectangle((0, 0), 120, 160, fc="#f8f9fa", ec="#adb5bd", lw=0.6))
    tx.text(3, 154, "CÓMO TRABAJA LA ESTRUCTURA", fontsize=9, weight="bold", color=AZ, va="center")
    yy = 144
    for l in c["texto"]:
        tx.text(3, yy, l, fontsize=6.9, va="center", color="#222")
        yy -= 10.5
    tx.text(3, 14, "Datos comunes: H = 2,80 m · 16 alzadas de 0,175 m · pedada 0,28 m\n"
                   "2a + p = 0,63 m (Blondel) · ancho mínimo 1,00 m · altura libre ≥ 2,00 m",
            fontsize=5.8, color="#555", va="center", linespacing=1.5)
    leyenda(fig, 292, 50, 120, 58)
    pdf.savefig(fig)
    plt.close(fig)


def lamina_caratula(pdf, total):
    fig = plt.figure(figsize=(PW * MM, PH * MM))
    m_ = marco(fig, 1, total, "TIPOS DE ESCALERA RESUELTOS CON SU ESTRUCTURA", "Carátula, generalidades e índice")
    [t_.set_text("Esc. indicada") for t_ in m_.texts if t_.get_text().startswith("Esc.")]
    ax = ax_mm(fig, 16, 52, 390, 222)
    ax.set_xlim(0, 390)
    ax.set_ylim(0, 222)
    ax.axis("off")
    ax.text(0, 205, "ESCALERAS: FORMAS Y ESTRUCTURA", fontsize=24, weight="bold", color=AZ)
    ax.text(0, 192, "Cada lámina muestra la Planta Baja (corte a +1,20), el Primer Piso con la estructura del entrepiso,"
                    " el corte desarrollado y un corte transversal.", fontsize=10, color="#333")
    col1 = ["GENERALIDADES",
            "· Altura entre pisos H = 2,80 m → 16 alzadas de 0,175 m.",
            "· Pedada p = 0,28 m.  Blondel: 2a + p = 0,63 m (entre 0,61 y 0,65).",
            "· Ancho útil mínimo 1,00 m (vivienda 0,90 m).",
            "· Altura libre sobre cualquier escalón ≥ 2,00 m: por eso el hueco",
            "  empieza a ~0,84 m del arranque (3 pedadas).",
            "· Descanso: largo ≥ ancho del tramo; máximo 12-15 alzadas por tramo.",
            "· Línea de huella a 0,50 m del lado interior (compensadas / caracol).",
            "",
            "PARTES",
            "· Tramo, descanso, ojo, arranque, llegada, zanca, baranda.",
            "· Hueco: abertura en la losa del entrepiso, bordeada por vigas",
            "  o tabiques; la viga de llegada recibe la losa de escalera."]
    col2 = ["ESQUEMAS ESTRUCTURALES",
            "· LOSA RAMPA / QUEBRADA: losa inclinada que trabaja en el sentido de",
            "  la marcha, apoyada en viga de fundación, descansos y viga de llegada.",
            "  h ≈ luz horizontal / 25 (mín. 10-12 cm).",
            "· TABIQUES de H°A°: apoyo continuo para descansos y tramos; reemplazan",
            "  vigas y columnas en sus bordes y rigidizan (núcleo).",
            "· ZANCAS: vigas inclinadas (una central o dos laterales) que reciben",
            "  los escalones; h ≈ L/10 a L/12.",
            "· MÉNSULAS: escalones en voladizo empotrados en tabique o columna",
            "  central (caracol); armadura principal arriba.",
            "· Reglas del curso: columnas entre 2,50 y 6,00 m, no se apean;",
            "  las vigas sí pueden apoyar sobre vigas (en naranja)."]
    for col, xx in [(col1, 0), (col2, 200)]:
        yy = 175
        for k, t in enumerate(col):
            bold = t and t == t.upper() and not t.startswith("·")
            ax.text(xx, yy, t, fontsize=9.6 if bold else 8.4, weight="bold" if bold else "normal", color=AZ if bold else "#222")
            yy -= 8.4
    ind = ["ÍNDICE"] + [f"Lámina {k + 2}:  " + c["nombre"] for k, c in enumerate(CASOS)] + [f"Lámina {len(CASOS) + 2}:  Cuadro comparativo"]
    yy = 62
    for k, t in enumerate(ind):
        ax.text(0 if k < 8 else 200, yy if k < 8 else 62 - (k - 7) * 7.0, t, fontsize=9.6 if k == 0 else 7.6,
                weight="bold" if k == 0 else "normal", color=AZ if k == 0 else "#222")
        if k < 8:
            yy -= 7.0
    leyenda(fig, 292, 50 + 0, 120, 0.01) if False else None
    pdf.savefig(fig)
    plt.close(fig)


def lamina_cuadro(pdf, n, total):
    fig = plt.figure(figsize=(PW * MM, PH * MM))
    m_ = marco(fig, n, total, "CUADRO COMPARATIVO: ¿QUÉ ESTRUCTURA PARA CADA ESCALERA?", "Cuadro comparativo")
    [t_.set_text("Esc. indicada") for t_ in m_.texts if t_.get_text().startswith("Esc.")]
    ax = ax_mm(fig, 16, 52, 390, 222)
    ax.set_xlim(0, 390)
    ax.set_ylim(0, 222)
    ax.axis("off")
    cab = ["Tipo", "Planta (m)", "Elemento portante", "Apoyos", "Vigas / tabiques", "Cuándo conviene"]
    filas = [
        ["1 Recta, losa rampa", "4,20 x 1,00", "Losa rampa h=17", "VF + viga de llegada", "Vigas (V5,V6 sobre vigas)", "Pasillos largos, simple y económica"],
        ["2 Recta con descanso", "5,30 x 1,00", "2 losas h=12", "VF, tabique, llegada", "Tabique bajo descanso", "Luz total grande: se parte en dos"],
        ["3 En L con descanso", "3,64 x 2,78", "Losas + descanso", "Tabiques en L", "Tabiques T1-T2 + V5", "Cajas en esquina"],
        ["4 En U, tabique de fondo", "3,36 x 2,40", "Losa quebrada h=12", "VF, T1, llegada", "Tabique de fondo", "La más compacta para viviendas"],
        ["5 En U, tabique central", "3,36 x 2,40", "Escalones en ménsula", "Tabique central", "Tabiques T1-T2", "Muros laterales libres, muy rígida"],
        ["6 Recta en ménsula", "4,20 x 1,00", "Escalones voladizo 1,00", "Tabique lateral", "Tabique reemplaza viga", "Escalera 'flotante' de diseño"],
        ["7 Zanca central", "4,20 x 1,00", "Zanca 20x45", "VF + viga de llegada", "Zanca + vigas", "Liviana, a la vista"],
        ["8 Dos zancas laterales", "4,20 x 1,00", "Zancas 15x40 + losetas", "VF + viga de llegada", "Zancas + vigas", "Abierta; también metálica/madera"],
        ["9 Helicoidal", "Ø 2,10", "Escalones ménsula", "Columna central", "Marco de 4 vigas", "Poco espacio, uso secundario"],
        ["10 Tres tramos (núcleo)", "2,02 x 2,92", "3 losas h=10", "Tabiques (caja)", "3 tabiques, sin columnas", "Edificios: núcleo rigidizador"],
        ["11 Compensada", "2,68 x 2,68", "Losa alabeada h=14", "VF, tabique en L, llegada", "Tabiques + V5", "Compacta, sin descanso"],
    ]
    anch = [62, 32, 62, 64, 66, 104]
    xs = [0]
    for a in anch:
        xs.append(xs[-1] + a)
    y = 200
    ax.add_patch(Rectangle((0, y - 6), xs[-1], 12, fc=AZ))
    for t, x in zip(cab, xs):
        ax.text(x + 2, y, t, color="white", fontsize=8.2, weight="bold", va="center")
    for k, f in enumerate(filas):
        y -= 14
        if k % 2 == 0:
            ax.add_patch(Rectangle((0, y - 7), xs[-1], 14, fc="#f1f3f5"))
        for t, x in zip(f, xs):
            ax.text(x + 2, y, t, fontsize=7.4, va="center")
    ax.text(0, 20, "Regla práctica: si hay un muro de hormigón disponible (caja, medianera, fondo), usarlo como TABIQUE portante; "
                   "si el espacio debe quedar libre, resolver con LOSA RAMPA entre vigas o con ZANCAS.\n"
                   "Las columnas nunca nacen sobre una escalera ni sobre una viga (no se apean); las vigas del hueco pueden apoyar sobre otras vigas.",
            fontsize=8, color=AZ, va="center", linespacing=1.6)
    pdf.savefig(fig)
    plt.close(fig)


def main(salida):
    total = len(CASOS) + 2
    with PdfPages(salida) as pdf:
        lamina_caratula(pdf, total)
        for k, c in enumerate(CASOS):
            lamina_caso(pdf, k + 2, total, c)
        lamina_cuadro(pdf, total, total)
    print("pdf:", salida)


if __name__ == "__main__":
    main(sys.argv[1])

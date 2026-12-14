"""Composición de plantas (arquitectura + estructura) reutilizable por PDF y video."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
import modelo as M
import arquitectura as A
import estructura as E

XLIM = (-6.2, 22.2)
YLIM = (-3.6, 12.4)


def base_arq(ax, piso, alpha=1.0, cotas=True, locales=True, gris=False):
    col = "#9a9a9a" if gris else A.GRIS_MURO
    A.dibujar_terreno(ax, piso, alpha=alpha)
    if piso == "PB":
        A.dibujar_muros(ax, A.MUROS_PB, color=col, alpha=alpha)
        A.dibujar_escalera(ax, "PB", alpha=alpha)
        A.dibujar_pleno(ax, alpha=alpha)
        # proyección doble altura y lucarnas (no hay en PB)
        x0, y0, x1, y1 = 10.2, 3.2, 15, 6.6
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="none", ec="#6c757d", lw=0.6, ls=(0, (4, 3)), alpha=alpha, zorder=2))
        ax.text(12.6, 4.15, "DOBLE ALTURA (proy.)", ha="center", fontsize=5.5, color="#6c757d", alpha=alpha, zorder=2)
        # proyección balcones
        for r in [(-1.2, 0, 0, 6.6), (15, 6.6, 16.5, 10)]:
            ax.add_patch(Rectangle((r[0], r[1]), r[2] - r[0], r[3] - r[1], fc="none", ec="#6c757d", lw=0.6, ls=(0, (4, 3)), alpha=alpha, zorder=2))
        ax.text(-0.6, 6.0, "balcón\n(proy.)", ha="center", va="center", fontsize=4.8, color="#6c757d", alpha=alpha, zorder=2)
        ax.text(15.75, 9.4, "balcón\n(proy.)", ha="center", va="center", fontsize=4.8, color="#6c757d", alpha=alpha, zorder=2)
        # isla cocina
        ax.add_patch(Rectangle((7.2, 7.3), 1.2, 1.9, fc="#eeeeee", ec="#555", lw=0.5, alpha=alpha, zorder=2))
        ax.text(7.8, 8.25, "isla", ha="center", va="center", fontsize=4.8, color="#555", alpha=alpha, zorder=2)
        # mesada
        ax.add_patch(Rectangle((6.5, 8.0), 0.6, 1.85, fc="#eeeeee", ec="#555", lw=0.5, alpha=alpha, zorder=2))
        if locales:
            A.dibujar_locales(ax, A.LOCALES_PB, alpha=alpha)
    else:
        A.dibujar_muros(ax, A.MUROS_1P, color=col, alpha=alpha)
        A.dibujar_escalera(ax, "1P", alpha=alpha)
        A.dibujar_pleno(ax, alpha=alpha)
        for (x1, y1, x2, y2) in A.BARANDAS_1P:
            ax.plot([x1, x2], [y1, y2], color="#444", lw=1.3, alpha=alpha, zorder=3)
            ax.plot([x1, x2], [y1, y2], color="white", lw=0.5, alpha=alpha, zorder=3)
        # balcones
        for r in [(-1.2, 0, 0, 6.6), (15, 6.6, 16.5, 10)]:
            ax.add_patch(Rectangle((r[0], r[1]), r[2] - r[0], r[3] - r[1], fc="#f1ece2", ec="none", alpha=alpha, zorder=0.8))
        ax.text(-0.6, 3.3, "BALCÓN\nFRENTE", rotation=90, ha="center", va="center", fontsize=5.5, weight="bold", alpha=alpha, zorder=6)
        ax.text(15.75, 8.3, "BALCÓN", rotation=90, ha="center", va="center", fontsize=5.5, weight="bold", alpha=alpha, zorder=6)
        # vacíos
        A.dibujar_vacio(ax, (6.4, 0, 9, 3.2), "VACÍO PATIO\nINTERNO", alpha=alpha)
        A.dibujar_vacio(ax, (10.2, 3.2, 15, 6.6), "DOBLE ALTURA\nsobre living", alpha=alpha)
        ax.text(9.6, 4.9, "PASARELA", rotation=90, ha="center", va="center", fontsize=5.5, weight="bold", alpha=alpha, zorder=6)
        # proyecciones de cubierta
        for r, t in [((3.8, 6.6, 6.4, 10), ""), (M.LUCARNA1, ""), (M.LUCARNA2, "")]:
            ax.add_patch(Rectangle((r[0], r[1]), r[2] - r[0], r[3] - r[1], fc="none", ec="#0077b6", lw=0.6, ls=(0, (3, 2)), alpha=alpha, zorder=5))
        ax.text(5.1, 9.6, "TRAGALUZ (proy.)", ha="center", fontsize=5, color="#0077b6", alpha=alpha, zorder=6,
                bbox=dict(fc="white", ec="none", pad=0.3, alpha=0.8 * alpha))
        ax.text(5.0, 3.5, "lucarna", ha="center", fontsize=4.6, color="#0077b6", alpha=alpha, zorder=6)
        ax.text(10.2, 8.25, "lucarna", ha="center", fontsize=4.6, color="#0077b6", alpha=alpha, zorder=6)
        # alero (proy.)
        ax.add_patch(Rectangle((15, 0), 0.8, 3.2, fc="none", ec="#6c757d", lw=0.6, ls=(0, (4, 3)), alpha=alpha, zorder=2))
        ax.text(15.4, 1.6, "alero", rotation=90, ha="center", va="center", fontsize=4.8, color="#6c757d", alpha=alpha, zorder=2)
        if locales:
            A.dibujar_locales(ax, A.LOCALES_1P, alpha=alpha)
    if cotas:
        A.cotas_arquitectura(ax, piso, alpha=alpha)
        A.niveles(ax, piso, alpha=alpha)


def plano_estructura(ax, nivel, cols=None, vigas=None, losas=None, hi=(), ejes=True, huecos=None,
                     cotas=True, arq_alpha=0.28, ejes_hi=False, losas_flechas=True, vigas_mod=None):
    piso = "PB" if nivel == "E" else "1P"
    base_arq(ax, piso, alpha=arq_alpha, cotas=False, locales=True, gris=True)
    if ejes:
        E.dibujar_ejes(ax, hi=ejes_hi)
    VV = M.VIGAS_E if nivel == "E" else M.VIGAS_T
    LL = M.LOSAS_E if nivel == "E" else M.LOSAS_T
    HH = M.HUECOS_E if nivel == "E" else M.HUECOS_T
    if vigas_mod:
        VV = {k: dict(v, **vigas_mod.get(k, {})) for k, v in VV.items()}
    if huecos is None and losas:
        huecos = list(HH)
    if huecos:
        E.dibujar_huecos(ax, {k: HH[k] for k in huecos if k in HH})
    if losas is not None:
        E.dibujar_losas(ax, LL, nombres=losas, hi=hi, flechas=losas_flechas)
    if vigas is not None:
        E.dibujar_vigas(ax, VV, nombres=vigas, hi=hi)
    if cols is not None:
        E.dibujar_columnas(ax, nombres=cols, hi=hi)
    if cotas:
        E.cotas_estructura(ax, nivel)


def preparar_ax(ax):
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    ax.set_aspect("equal")
    ax.axis("off")


def marcador(ax, x, y, n, color="#e63946", r=0.42, fs=8):
    ax.add_patch(Circle((x, y), r, fc=color, ec="white", lw=1.2, zorder=40))
    ax.text(x, y, str(n), ha="center", va="center", color="white", fontsize=fs, weight="bold", zorder=41)


if __name__ == "__main__":
    import sys
    for nombre, fn in [
        ("test_pb", lambda ax: base_arq(ax, "PB")),
        ("test_1p", lambda ax: base_arq(ax, "1P")),
        ("test_E", lambda ax: plano_estructura(ax, "E", cols=list(M.COLUMNAS), vigas=list(M.VIGAS_E), losas=list(M.LOSAS_E))),
        ("test_T", lambda ax: plano_estructura(ax, "T", cols=list(M.COLUMNAS), vigas=list(M.VIGAS_T), losas=list(M.LOSAS_T))),
    ]:
        fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
        ax = fig.add_axes([0.01, 0.01, 0.98, 0.98])
        preparar_ax(ax)
        fn(ax)
        fig.savefig(f"{sys.argv[1]}/{nombre}.png")
        plt.close(fig)

"""PDF A3 apaisado con los planos ANTES (arquitectura + conflictos) y DESPUÉS (estructura), cortes y planillas.

Uso: python3 pdf.py salida.pdf
"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle, FancyArrowPatch

import modelo as M
import arquitectura as A
import estructura as E
import planos as P
import corte as K
from guion import CONFLICTOS

MM = 1 / 25.4
PW, PH = 420, 297
AZ = "#14213d"
RJ = "#e63946"


def ax_mm(fig, x, y, w, h):
    return fig.add_axes([x / PW, y / PH, w / PW, h / PH])


def marco(fig, n, total, titulo, sub, escala, estado):
    ax = ax_mm(fig, 0, 0, PW, PH)
    ax.set_xlim(0, PW)
    ax.set_ylim(0, PH)
    ax.axis("off")
    ax.add_patch(Rectangle((10, 8), PW - 18, PH - 16, fc="none", ec="black", lw=1.0))
    # rótulo
    x0, y0, w, h = PW - 128, 8, 120, 44
    ax.add_patch(Rectangle((x0, y0), w, h, fc="white", ec="black", lw=0.8))
    for yy in (y0 + 30, y0 + 20, y0 + 10):
        ax.plot([x0, x0 + w], [yy, yy], color="black", lw=0.5)
    ax.plot([x0 + 85, x0 + 85], [y0, y0 + 20], color="black", lw=0.5)
    ax.text(x0 + 3, y0 + 40, "UNIVERSIDAD NACIONAL DE MORENO", fontsize=7.5, weight="bold", va="center")
    ax.text(x0 + 3, y0 + 34.5, "Arquitectura · 4° año · ESTRUCTURAS 2", fontsize=6.5, va="center")
    ax.text(x0 + 3, y0 + 25, titulo, fontsize=7.2, weight="bold", va="center")
    ax.text(x0 + 3, y0 + 15, sub, fontsize=6.0, va="center")
    ax.text(x0 + 3, y0 + 5, "Alumno/a: ____________________   Fecha: 12/2026", fontsize=5.8, va="center")
    ax.text(x0 + 102.5, y0 + 15, f"Esc. {escala}", fontsize=6.5, ha="center", va="center")
    ax.text(x0 + 102.5, y0 + 5, f"Lámina {n}/{total}", fontsize=6.5, ha="center", va="center", weight="bold")
    col = "#6c757d" if estado == "ANTES" else ("#2a9d8f" if estado == "DESPUÉS" else AZ)
    if estado:
        ax.add_patch(Rectangle((14, PH - 22), 46, 10, fc=col, ec="none"))
        ax.text(37, PH - 17, estado + (" de resolver" if estado in ("ANTES", "DESPUÉS") else ""), color="white",
                fontsize=8, weight="bold", ha="center", va="center")
    ax.text(64, PH - 17, titulo, fontsize=12, weight="bold", color=AZ, va="center")
    return ax


def plano_1a100(fig, fn, y=112, x=12):
    """Ubica un plano a escala 1:100 real (1 m = 10 mm)."""
    xl, yl = P.XLIM, P.YLIM
    w = (xl[1] - xl[0]) * 10
    h = (yl[1] - yl[0]) * 10
    ax = ax_mm(fig, x, y, w, h)
    ax.set_xlim(*xl)
    ax.set_ylim(*yl)
    ax.set_aspect("equal")
    ax.axis("off")
    fn(ax)
    return ax


def caja_texto(fig, x, y, w, h, titulo, lineas, fs=6.3):
    ax = ax_mm(fig, x, y, w, h)
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), w, h, fc="white", ec="#adb5bd", lw=0.6))
    ax.text(3, h - 4, titulo, fontsize=7.2, weight="bold", color=AZ, va="center")
    yy = h - 9.5
    for l in lineas:
        ax.text(3, yy, l, fontsize=fs, va="center", color="#222")
        yy -= fs * 0.62
    return ax


def leyenda_estr(fig, x, y, w=96, h=72):
    ax = ax_mm(fig, x, y, w, h)
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), w, h, fc="white", ec="#adb5bd", lw=0.6))
    ax.text(3, h - 4, "REFERENCIAS", fontsize=7.2, weight="bold", color=AZ, va="center")
    it = [("col", "Columna C (20x20 / 25x25)"), ("viga", "Viga V (b x h en cm)"), ("inv", "Viga invertida (losa baja)"),
          ("cruz", "Losa cruzada (relación < 2)"), ("uni", "Losa unidireccional (relación ≥ 2)"),
          ("vol", "Voladizo LV: flecha apoyo → borde libre"), ("lb", "Losa baja"), ("hueco", "Hueco / vacío"),
          ("ref", "Barras de refuerzo de hueco"), ("eje", "Eje estructural")]
    yy = h - 11
    for k, t in it:
        x0 = 4
        if k == "col":
            ax.add_patch(Rectangle((x0 + 3, yy - 1.5), 3, 3, fc="black"))
        elif k in ("viga", "inv"):
            fc, ec, ls, ht = (E.VIGA_FC, E.VIGA_EC, "-", None) if k == "viga" else (E.INV_FC, E.INV_EC, (0, (3, 1.5)), "////")
            ax.add_patch(Rectangle((x0, yy - 1), 12, 2, fc=fc, ec=ec, ls=ls, hatch=ht, lw=.6))
        elif k == "cruz":
            ax.add_patch(FancyArrowPatch((x0, yy), (x0 + 12, yy), arrowstyle="<|-|>", mutation_scale=5, color=AZ, lw=.6))
            ax.add_patch(FancyArrowPatch((x0 + 6, yy - 2.5), (x0 + 6, yy + 2.5), arrowstyle="<|-|>", mutation_scale=5, color=AZ, lw=.6))
        elif k == "uni":
            ax.add_patch(FancyArrowPatch((x0, yy), (x0 + 12, yy), arrowstyle="<|-|>", mutation_scale=5, color=AZ, lw=.6))
        elif k == "vol":
            ax.add_patch(Rectangle((x0, yy - 2), 12, 4, fc="#d8f3dc", ec=AZ, lw=.5))
            ax.plot([x0, x0], [yy - 2, yy + 2], color=AZ, lw=1.8)
            ax.add_patch(FancyArrowPatch((x0 + 1, yy), (x0 + 11, yy), arrowstyle="-|>", mutation_scale=5, color=AZ, lw=.6))
        elif k == "lb":
            ax.add_patch(Rectangle((x0, yy - 2), 12, 4, fc=E.LB_FC, ec="#f4a261", hatch="...", lw=.5))
        elif k == "hueco":
            ax.add_patch(Rectangle((x0, yy - 2), 12, 4, fc="white", ec="#495057", lw=.5))
            ax.plot([x0, x0 + 12], [yy - 2, yy + 2], color="#495057", lw=.5)
            ax.plot([x0, x0 + 12], [yy + 2, yy - 2], color="#495057", lw=.5)
        elif k == "ref":
            ax.add_patch(Rectangle((x0 + 2, yy - 1.5), 8, 3, fc="none", ec="#9d0208", ls=(0, (2, 1)), lw=.5))
        elif k == "eje":
            ax.plot([x0, x0 + 12], [yy, yy], color="#7a7a7a", lw=.5, ls=(0, (8, 2, 1.5, 2)))
        ax.text(20, yy, t, fontsize=6.0, va="center")
        yy -= 6.0


def f(v):
    return f"{v:.2f}".replace(".", ",")


def tabla(fig, x, y, w, h, titulo, cab, filas, anchos, fs=5.6):
    ax = ax_mm(fig, x, y, w, h)
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    ax.text(0, h - 3, titulo, fontsize=7.5, weight="bold", color=AZ, va="center")
    rh = max(3.6, fs * 0.78)
    yy = h - 8
    xs = [0]
    for a in anchos:
        xs.append(xs[-1] + a)
    ax.add_patch(Rectangle((0, yy - rh / 2), xs[-1], rh, fc=AZ, ec="none"))
    for c, xx in zip(cab, xs):
        ax.text(xx + 1, yy, c, fontsize=fs, color="white", weight="bold", va="center")
    for i, fila in enumerate(filas):
        yy -= rh
        if i % 2 == 0:
            ax.add_patch(Rectangle((0, yy - rh / 2), xs[-1], rh, fc="#f1f3f5", ec="none"))
        for c, xx in zip(fila, xs):
            ax.text(xx + 1, yy, str(c), fontsize=fs, va="center", color="#222")


# ------------------------------------------------------------------ láminas
def main(salida):
    total = 8
    with PdfPages(salida) as pdf:
        # 1 carátula
        fig = plt.figure(figsize=(PW * MM, PH * MM))
        marco(fig, 1, total, "Diseño de estructura en planta - Vivienda entre medianeras", "Carátula, criterios e índice", "-", "")
        ax = ax_mm(fig, 20, 60, 380, 210)
        ax.set_xlim(0, 380)
        ax.set_ylim(0, 210)
        ax.axis("off")
        ax.text(0, 190, "DISEÑO DE UNA ESTRUCTURA EN PLANTA", fontsize=26, weight="bold", color=AZ)
        ax.text(0, 176, "Vivienda de dos plantas entre medianeras · Hormigón armado", fontsize=14, color=RJ)
        ax.text(0, 160, "Lote 10,00 x 24,00 m · Superficie cubierta ≈ 245 m² · Planta Baja + Primer Piso", fontsize=10.5, color="#333")
        txt = [
            "CRITERIOS DE DISEÑO",
            "· Columnas: separación mínima 2,50 m y máxima 6,00 m. Todas en cruces de ejes y dentro de muros o esquinas.",
            "· Las columnas NO se apean: continúan de la fundación al techo. Las vigas SÍ pueden apoyar sobre vigas (V4, V11, VT3).",
            "· Losas: lado mayor / lado menor < 2 → cruzada ; ≥ 2 → unidireccional (trabaja en la luz corta).",
            "· Voladizos: se empotran en la losa vecina armada en la misma dirección (LV1→L9/L5, LV2→L8, LV3→L4, LTV1→LT10).",
            "· Losa baja: la losa apoya en la cara inferior de las vigas, que quedan invertidas (V3, V11): living sin vigas a la vista.",
            "· Predimensionado: losas cruzadas h ≈ luz menor/40 (mín. 10-12 cm) ; voladizos h ≈ L/10 ; vigas h ≈ L/10 a L/12.",
            "· Nomenclatura: C columna, V viga (VT techo), L losa (LT techo), LV voladizo. Numeración de izq. a der. y de arriba hacia abajo.",
        ]
        yy = 140
        for i, t in enumerate(txt):
            ax.text(0, yy, t, fontsize=9.5 if i else 11, weight="bold" if i == 0 else "normal", color=AZ if i == 0 else "#222")
            yy -= 9
        ind = ["ÍNDICE", "1  Carátula y criterios", "2  Planta Baja - arquitectura (ANTES)", "3  Primer Piso - arquitectura (ANTES)",
               "4  Superposición y conflictos (ANTES)", "5  Estructura sobre PB - entrepiso (DESPUÉS)",
               "6  Estructura sobre 1er piso - techo (DESPUÉS)", "7  Cortes: losa baja y vigas invertidas", "8  Planillas de columnas, vigas y losas"]
        yy = 60
        for i, t in enumerate(ind):
            ax.text(0, yy, t, fontsize=9.5 if i else 11, weight="bold" if i == 0 else "normal", color=AZ if i == 0 else "#222")
            yy -= 7
        ax2 = ax_mm(fig, 200, 52, 200, 70)
        P.preparar_ax(ax2)
        ax2.set_xlim(-2, 18)
        ax2.set_ylim(-1, 12.2)
        P.plano_estructura(ax2, "E", cols=list(M.COLUMNAS), vigas=list(M.VIGAS_E), losas=list(M.LOSAS_E), cotas=False)
        pdf.savefig(fig)
        plt.close(fig)

        # 2 PB
        fig = plt.figure(figsize=(PW * MM, PH * MM))
        marco(fig, 2, total, "PLANTA BAJA - Arquitectura", "Plano de proyecto sin estructura", "1:100", "ANTES")
        plano_1a100(fig, lambda ax: P.base_arq(ax, "PB"), y=100)
        caja_texto(fig, 300, 56, 112, 44, "PROGRAMA PLANTA BAJA", [
            "Cochera 6,40x3,20 · Hall 3,80x3,40 · Dormitorio PB 3,80x3,40",
            "Toilette 2,60x1,60 + pleno 0,60x0,60 · Pasillo · Escalera en U",
            "Cocina-comedor 2,60x6,80 integrada al living",
            "Living-comedor 6,00x6,80 SIN columnas interiores",
            "Galería semicubierta 6,00x3,20 · Patio interno 2,60x3,20",
            "Patios externos: jardín de frente 3,00 · patio de fondo 6,00"])
        caja_texto(fig, 12, 56, 120, 40, "NOTAS", [
            "Cotas en metros, entre ejes de muros / ejes estructurales.",
            "Muros exteriores y medianeras 0,30 · tabiques 0,15 · muros de patio 0,20.",
            "Doble altura y balcones del 1er piso en proyección (trazos).",
            "NPT ±0,00 · galería y vereda -0,05."])
        pdf.savefig(fig)
        plt.close(fig)

        # 3 1P
        fig = plt.figure(figsize=(PW * MM, PH * MM))
        marco(fig, 3, total, "PRIMER PISO - Arquitectura", "Plano de proyecto sin estructura", "1:100", "ANTES")
        plano_1a100(fig, lambda ax: P.base_arq(ax, "1P"), y=100)
        caja_texto(fig, 300, 56, 112, 44, "PROGRAMA PRIMER PISO", [
            "Estar íntimo · Dormitorios 2 y 3 · Dormitorio principal",
            "Baño 1 (sobre toilette, lucarna) · Baño 2 (sobre living, lucarna)",
            "Dormitorio 1 sobre el living + balcón trasero 1,50",
            "Doble altura 4,80x3,40 · Pasarela 1,20 sobre la doble altura",
            "Balcón frontal 1,20 · Tragaluz sobre escalera · Alero 0,80",
            "Estudio abierto al patio interno"])
        caja_texto(fig, 12, 56, 120, 40, "NOTAS", [
            "Tragaluz y lucarnas: proyección de la cubierta (trazos azules).",
            "Vacíos con cruz: patio interno y doble altura.",
            "NPT +3,00 · balcones +2,90 / +2,88.",
            "Muros del baño 2 y dormitorio 1 NO coinciden con muros de PB."])
        pdf.savefig(fig)
        plt.close(fig)

        # 4 superposición
        fig = plt.figure(figsize=(PW * MM, PH * MM))
        marco(fig, 4, total, "SUPERPOSICIÓN PB + 1er PISO - Conflictos", "Muros PB en gris, muros 1er piso en rojo", "1:100", "ANTES")

        def sup(ax):
            A.dibujar_terreno(ax, "PB", alpha=0.5, etiquetas=False)
            A.dibujar_muros(ax, A.MUROS_PB, color="#8d99ae", alpha=0.9, aberturas=False)
            A.dibujar_muros(ax, A.MUROS_1P, color=RJ, alpha=0.55, aberturas=False, z=4)
            for (x1, y1, x2, y2) in A.BARANDAS_1P:
                ax.plot([x1, x2], [y1, y2], color=RJ, lw=0.8, alpha=0.6, zorder=4)
            A.dibujar_vacio(ax, (10.2, 3.2, 15, 6.6), "doble altura", color=RJ, alpha=0.8)
            A.dibujar_vacio(ax, (6.4, 0, 9, 3.2), "patio", color="#2d6a4f", alpha=0.8)
            A.dibujar_vacio(ax, (3.8, 6.6, 6.4, 10), "escalera", color="#495057", alpha=0.8)
            A.dibujar_pleno(ax)
            A.cotas_arquitectura(ax, "1P", alpha=0.6)
            for (x, y, n) in CONFLICTOS:
                P.marcador(ax, x, y, n, r=0.38, fs=7)
        plano_1a100(fig, sup, y=100)
        caja_texto(fig, 12, 52, 280, 46, "CONFLICTOS A RESOLVER", [
            "1  Muros del baño 2 y dormitorio 1 sobre el living: una viga normal colgaría a la vista.",
            "2  Doble altura sin losa + pasarela que debe llegar al dormitorio principal sin vigas sobre el living.",
            "3  Cocina integrada al living: 8,60 m sin muros sobre el eje C (máximo 6,00 m entre columnas).",
            "4  Balcón frontal sobre la cochera: la losa de 6,40x3,20 sería unidireccional en el sentido equivocado.",
            "5-6  Huecos de escalera (con tragaluz) y patio interno.   7  Pleno que atraviesa las losas, baños apilados.",
            "8  Balcón trasero: no puede llevar columna en la punta (no se apean).   9  Galería abierta de 6,00 m (límite)."], fs=6.2)
        pdf.savefig(fig)
        plt.close(fig)

        # 5 y 6 estructura
        for n, nv, tit, notas in [
            (5, "E", "ESTRUCTURA SOBRE PLANTA BAJA (entrepiso +3,00)", [
                "1  L3 y L4 LOSA BAJA con V3 (20x55) y V11 (20x40) INVERTIDAS: cielorraso del living plano.",
                "   V11 apoya sobre V3 y V1 (viga sobre viga). El relleno de la losa baja aloja los desagües del baño 2.",
                "2  LV2 pasarela en voladizo 1,20 desde V10, empotrada en L8. Sin viga entre C15 y C10 (ventanal doble altura).",
                "3  C9 (25x25) en el tabique cocina/living: C8-C9 2,60 y C9-C10 6,00.",
                "4  Tramo A-B de V8 sobre la cochera: L9 y L10 cruzadas para empotrar LV1 (balcón 1,20).",
                "5-6  Huecos de escalera y patio enmarcados por vigas de ejes.  7  V4 brochal (15x30) apoyada en V8 y V9.",
                "8  LV3 balcón 1,50 en voladizo desde V13 (losa baja: 12 cm bajo el piso interior).  9  L11 6,00x3,20 rel. 1,88 → cruzada."]),
            (6, "T", "ESTRUCTURA SOBRE PRIMER PISO (techo +6,00)", [
                "· Las 20 columnas continúan desde la fundación: no hay columnas apeadas.",
                "· Sin losa baja ni vigas invertidas (no hay locales sobre el techo).",
                "· Tragaluz sobre escalera enmarcado por VT1, VT2, VT7 y VT8.",
                "· Lucarnas 0,80x0,80 en baños (LT6 y LT3) y salida de pleno (LT5): barras de refuerzo, sin vigas.",
                "· VT3 brochal apoyada en VT7 y VT8.  VT10 completa: dintel del ventanal de doble altura.",
                "· LT9 6,40x3,20 → relación 2,0 → UNIDIRECCIONAL (VT7 sin tramo A-B).",
                "· LTV1 alero 0,80 en voladizo desde VT10, empotrado en LT10."])]:
            fig = plt.figure(figsize=(PW * MM, PH * MM))
            marco(fig, n, total, tit, "Columnas, vigas y losas numeradas, con cotas y dirección de armado", "1:100", "DESPUÉS")
            V = list(M.VIGAS_E if nv == "E" else M.VIGAS_T)
            L = list(M.LOSAS_E if nv == "E" else M.LOSAS_T)

            def est(ax, nv=nv, V=V, L=L):
                P.plano_estructura(ax, nv, cols=list(M.COLUMNAS), vigas=V, losas=L, arq_alpha=0.22)
                if nv == "E":
                    # líneas de corte
                    for (x1, y1, x2, y2, t) in [(5.6, 8.3, 17.0, 8.3, "A"), (12.5, -0.9, 12.5, 11.0, "B")]:
                        ax.plot([x1, x2], [y1, y2], color="#6a040f", lw=0.9, ls=(0, (12, 3, 2, 3)), zorder=30)
                        for (xx, yy) in [(x1, y1), (x2, y2)]:
                            ax.text(xx, yy, t, fontsize=7, weight="bold", color="#6a040f", ha="center", va="center",
                                    bbox=dict(fc="white", ec="#6a040f", boxstyle="circle,pad=0.2", lw=0.6), zorder=31)
            plano_1a100(fig, est, y=100)
            caja_texto(fig, 12, 52, 280, 46, "DECISIONES DE DISEÑO", notas, fs=6.1)
            leyenda_estr(fig, 300, 56 + 0, 112 - 0, 44 + 0) if False else None
            leyenda_estr(fig, 330, 100, 80, 66)
            pdf.savefig(fig)
            plt.close(fig)

        # 7 cortes
        fig = plt.figure(figsize=(PW * MM, PH * MM))
        marco(fig, 7, total, "CORTES - Losa baja y vigas invertidas", "Corte A-A por baño 2 / dormitorio 1 · Corte B-B por la doble altura", "1:60", "DESPUÉS")
        ax = ax_mm(fig, 16, 118, 22.8 * 1000 / 60, 7.5 * 1000 / 60)
        K.dibujar_cortes(ax)
        caja_texto(fig, 12, 56, 280, 54, "¿QUÉ ES UNA LOSA BAJA?", [
            "En una losa normal la losa está arriba y la viga cuelga por debajo (V10 en la cocina).",
            "En una LOSA BAJA la losa se apoya en la cara INFERIOR de las vigas: las vigas quedan INVERTIDAS, sobresaliendo hacia arriba.",
            "V11 (20x40) queda enrasada con el piso terminado: dentro del relleno, bajo el muro baño/dormitorio (se puede pasar por la puerta).",
            "V3 (20x55, luz 6,00) sobresale 10 cm sobre el piso y forma el zócalo de la baranda de la doble altura.",
            "El cielorraso del living queda plano en +2,55: ninguna viga cruza el living.",
            "El relleno de ~28 cm sobre la losa baja aloja los desagües del baño 2 (no cuelgan sobre el living).",
            "El balcón LV3 continúa la losa baja: queda 12 cm por debajo del piso interior (corte de agua)."], fs=6.4)
        pdf.savefig(fig)
        plt.close(fig)

        # 8 planillas
        fig = plt.figure(figsize=(PW * MM, PH * MM))
        marco(fig, 8, total, "PLANILLAS - Columnas, vigas y losas", "Predimensionado y apoyos de cada elemento", "-", "DESPUÉS")
        filas = []
        for nm, c in M.COLUMNAS.items():
            obs = {"C9": "en tabique cocina/living (resuelve 8,60 m)", "C10": "fachada doble altura", "C15": "fachada doble altura / galería",
                   "C19": "galería (luz 6,00)", "C20": "galería (luz 6,00)", "C11": "macizo portón/acceso"}.get(nm, "")
            filas.append([nm, c["eje"], f"{int(c['b']*100)}x{int(c['d']*100)}", "PB → techo", obs])
        tabla(fig, 14, 52, 150, 112, "COLUMNAS (no se apea ninguna)", ["Col.", "Eje", "Sección", "Continuidad", "Observaciones"],
              filas, [12, 14, 16, 22, 80])
        filas = []
        for nm, v in list(M.VIGAS_E.items()) + list(M.VIGAS_T.items()):
            luz = abs(v["x2"] - v["x1"]) + abs(v["y2"] - v["y1"])
            filas.append([nm, v["apoyos"], f(luz), f"{int(v['b']*100)}x{int(v['h']*100)}", v["tipo"], v["nota"][:80]])
        tabla(fig, 170, 52, 240, 112, "VIGAS (entrepiso V / techo VT)", ["Viga", "Apoyos", "Long.", "b x h", "Tipo", "Observaciones"],
              filas, [12, 40, 12, 13, 18, 135], fs=5.0)
        filas = []
        for nm, l in list(M.LOSAS_E.items()) + list(M.LOSAS_T.items()):
            x0, y0, x1, y1 = l["r"]
            lx, ly = x1 - x0, y1 - y0
            rel = "-" if l["tipo"] == "voladizo" else f(max(lx, ly) / min(lx, ly))
            tipo = l["tipo"] + (" (losa baja)" if l["lb"] else "")
            filas.append([nm, f"{f(lx)} x {f(ly)}", rel, tipo, int(l["h"] * 100), l["apoyos"], l["nota"][:75]])
        tabla(fig, 14, 165, 396, 112, "LOSAS (entrepiso L / techo LT)", ["Losa", "Medidas", "Relación", "Tipo", "h cm", "Apoyos", "Observaciones"],
              filas, [14, 30, 16, 40, 12, 60, 110], fs=5.0)
        pdf.savefig(fig)
        plt.close(fig)
    print("pdf:", salida)


if __name__ == "__main__":
    main(sys.argv[1])

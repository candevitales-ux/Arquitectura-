"""Genera los cuadros, la narración (gTTS) y arma el video final con ffmpeg.

Uso: python3 video.py <carpeta_trabajo> <video_salida.mp4> [--solo-cuadros]
"""
import os
import sys
import json
import subprocess
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, FancyBboxPatch

import modelo as M
import arquitectura as A
import estructura as E
import planos as P
import corte as K
from guion import PASOS, CONFLICTOS

W, H, DPI = 12.8, 7.2, 150
AZUL_OSC = "#14213d"
ACENTO = "#e63946"


# ------------------------------------------------------------------ paneles
def encabezado(fig, i, n, titulo):
    ax = fig.add_axes([0, 0.93, 1, 0.07])
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 1, 1, fc=AZUL_OSC, transform=ax.transAxes))
    paso = "" if i == 0 else f"{i}/{n - 1}  "
    ax.text(0.012, 0.5, paso + titulo, color="white", fontsize=15, weight="bold", va="center", transform=ax.transAxes)
    ax.text(0.988, 0.5, "ESTRUCTURAS 2 · Arquitectura 4° año · UNM", color="#fca311", fontsize=9.5, va="center", ha="right",
            transform=ax.transAxes)


def pie(fig, puntos):
    ax = fig.add_axes([0, 0, 1, 0.165])
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 1, 1, fc="#f1f3f5", transform=ax.transAxes))
    ax.add_patch(Rectangle((0, 0.97), 1, 0.03, fc="#fca311", transform=ax.transAxes))
    for k, t in enumerate(puntos):
        y = 0.80 - k * 0.30
        ax.text(0.015, y, "▸", color=ACENTO, fontsize=12, va="center", transform=ax.transAxes)
        ax.text(0.032, y, t, color=AZUL_OSC, fontsize=11.2, va="center", transform=ax.transAxes)


def leyenda(fig):
    ax = fig.add_axes([0.842, 0.18, 0.153, 0.74])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.02, 0.01), 0.96, 0.98, boxstyle="round,pad=0.0,rounding_size=0.03",
                                fc="white", ec="#adb5bd", lw=0.8))
    ax.text(0.5, 0.955, "REFERENCIAS", ha="center", fontsize=9, weight="bold", color=AZUL_OSC)
    items = [
        ("col", "Columna (C)"), ("viga", "Viga (V)"), ("inv", "Viga invertida"), ("hi", "Elemento nuevo"),
        ("cruz", "Losa cruzada"), ("uni", "Losa unidireccional"), ("vol", "Voladizo (LV)"), ("lb", "Losa baja"),
        ("hueco", "Hueco / vacío"), ("ref", "Refuerzo de hueco"), ("eje", "Eje estructural"),
    ]
    y = 0.885
    for k, t in items:
        x0 = 0.08
        if k == "col":
            ax.add_patch(Rectangle((x0 + .06, y - .018), .08, .036, fc="black"))
        elif k in ("viga", "inv", "hi"):
            fc, ec, ls, hatch = {"viga": (E.VIGA_FC, E.VIGA_EC, "-", None), "inv": (E.INV_FC, E.INV_EC, (0, (3, 1.5)), "////"),
                                 "hi": (E.HI_FC, E.HI_EC, "-", None)}[k]
            ax.add_patch(Rectangle((x0, y - .012), .26, .024, fc=fc, ec=ec, ls=ls, hatch=hatch, lw=.8))
        elif k == "cruz":
            ax.add_patch(FancyArrowPatch((x0, y), (x0 + .26, y), arrowstyle="<|-|>", mutation_scale=7, color=AZUL_OSC, lw=.8))
            ax.add_patch(FancyArrowPatch((x0 + .13, y - .035), (x0 + .13, y + .035), arrowstyle="<|-|>", mutation_scale=7, color=AZUL_OSC, lw=.8))
        elif k == "uni":
            ax.add_patch(FancyArrowPatch((x0, y), (x0 + .26, y), arrowstyle="<|-|>", mutation_scale=7, color=AZUL_OSC, lw=.8))
        elif k == "vol":
            ax.add_patch(Rectangle((x0, y - .025), .26, .05, fc="#d8f3dc", ec=AZUL_OSC, lw=.6))
            ax.plot([x0, x0], [y - .025, y + .025], color=AZUL_OSC, lw=2.2)
            ax.add_patch(FancyArrowPatch((x0 + .02, y), (x0 + .24, y), arrowstyle="-|>", mutation_scale=7, color=AZUL_OSC, lw=.8))
        elif k == "lb":
            ax.add_patch(Rectangle((x0, y - .025), .26, .05, fc=E.LB_FC, ec="#f4a261", hatch="...", lw=.6))
        elif k == "hueco":
            ax.add_patch(Rectangle((x0, y - .025), .26, .05, fc="white", ec="#495057", lw=.6))
            ax.plot([x0, x0 + .26], [y - .025, y + .025], color="#495057", lw=.6)
            ax.plot([x0, x0 + .26], [y + .025, y - .025], color="#495057", lw=.6)
        elif k == "ref":
            ax.add_patch(Rectangle((x0 + .05, y - .02), .16, .04, fc="none", ec="#9d0208", ls=(0, (2, 1)), lw=.6))
        elif k == "eje":
            ax.plot([x0, x0 + .26], [y, y], color="#7a7a7a", lw=.6, ls=(0, (10, 3, 2, 3)))
        ax.text(0.40, y, t, fontsize=7.8, va="center", color="#222")
        y -= 0.071
    ax.text(0.5, 0.08, "Columnas: 2,50 m ≤ s ≤ 6,00 m\nColumnas NO se apean\nVigas sí (viga sobre viga)",
            ha="center", va="center", fontsize=7.2, color=ACENTO, weight="bold", linespacing=1.3)


def ax_plano(fig, ancho=0.835, recorte=False):
    ax = fig.add_axes([0.003, 0.172, ancho, 0.755])
    P.preparar_ax(ax)
    if recorte:
        ax.set_xlim(-4.3, 18.0)
        ax.set_ylim(-3.0, 12.25)
    return ax


def titulo_plano(ax, t, recorte=False):
    x, y = ax.get_xlim()[0] + 0.15, ax.get_ylim()[0] + 0.15
    ax.text(x, y, t, fontsize=11, weight="bold", color=AZUL_OSC, va="bottom",
            bbox=dict(fc="white", ec=AZUL_OSC, lw=0.8, pad=3))


# ------------------------------------------------------------------ escenas
def esc_portada(fig):
    ax = fig.add_axes([0, 0, 1, 0.93])
    ax.axis("off")
    ax.text(0.04, 0.80, "DISEÑO DE UNA ESTRUCTURA", fontsize=25, weight="bold", color=AZUL_OSC, transform=ax.transAxes)
    ax.text(0.04, 0.715, "EN PLANTA", fontsize=25, weight="bold", color=ACENTO, transform=ax.transAxes)
    ax.text(0.04, 0.61, "Vivienda entre medianeras · Planta Baja + Primer Piso\nHormigón armado: columnas, vigas y losas",
            fontsize=14, color="#333", transform=ax.transAxes, linespacing=1.5)
    ax.text(0.04, 0.40, "Universidad Nacional de Moreno\nArquitectura · 4° año\nEstructuras 2", fontsize=13, color="#555",
            transform=ax.transAxes, linespacing=1.5)
    ax.text(0.04, 0.24, "Losa baja · Vigas invertidas · Doble altura · Pasarela · Balcones y voladizos\n"
                        "Patio interno · Escalera con tragaluz · Lucarnas · Pleno",
            fontsize=11, color=AZUL_OSC, transform=ax.transAxes, linespacing=1.6, style="italic")
    ax2 = fig.add_axes([0.50, 0.30, 0.50, 0.56])
    P.preparar_ax(ax2)
    ax2.set_xlim(-2, 18.5)
    ax2.set_ylim(-1.5, 12.4)
    P.plano_estructura(ax2, "E", cols=list(M.COLUMNAS), vigas=list(M.VIGAS_E), losas=list(M.LOSAS_E), cotas=False)


def _mini_losa(ax, x, y, w, h, tipo, titulo, sub):
    ax.add_patch(Rectangle((x, y), w, h, fc="#f8f9fa", ec=E.VIGA_EC, lw=2.5))
    cx, cy = x + w / 2, y + h / 2
    if tipo == "cruz":
        ax.add_patch(FancyArrowPatch((x + .3, cy), (x + w - .3, cy), arrowstyle="<|-|>", mutation_scale=14, color=AZUL_OSC, lw=1.4))
        ax.add_patch(FancyArrowPatch((cx, y + .3), (cx, y + h - .3), arrowstyle="<|-|>", mutation_scale=14, color=AZUL_OSC, lw=1.4))
    elif tipo == "uni":
        ax.add_patch(FancyArrowPatch((cx, y + .3), (cx, y + h - .3), arrowstyle="<|-|>", mutation_scale=14, color=AZUL_OSC, lw=1.4))
        ax.plot([x, x + w], [y, y], color=ACENTO, lw=4)
        ax.plot([x, x + w], [y + h, y + h], color=ACENTO, lw=4)
    else:
        ax.add_patch(Rectangle((x, y), w, h, fc="#d8f3dc", ec=AZUL_OSC, lw=1.2))
        ax.plot([x, x], [y, y + h], color=AZUL_OSC, lw=5)
        ax.add_patch(FancyArrowPatch((x + .1, cy), (x + w - .2, cy), arrowstyle="-|>", mutation_scale=14, color=AZUL_OSC, lw=1.4))
        ax.add_patch(Rectangle((x - 2.2, y - .3), 2.2, h + .6, fc="#f8f9fa", ec="#adb5bd", lw=1, ls="--"))
        ax.text(x - 1.1, cy, "losa\nvecina", ha="center", va="center", fontsize=8, color="#555")
    ax.text(cx, y + h + .45, titulo, ha="center", fontsize=11, weight="bold", color=AZUL_OSC)
    ax.text(cx, y - .55, sub, ha="center", va="top", fontsize=9, color="#333")


def esc_reglas(fig):
    ax = fig.add_axes([0.01, 0.18, 0.98, 0.74])
    ax.set_xlim(0, 30)
    ax.set_ylim(0, 14)
    ax.axis("off")
    # columnas
    ax.text(0.5, 13.0, "COLUMNAS", fontsize=13, weight="bold", color=ACENTO)
    xs = [1.0, 3.5, 9.5]
    for x in xs:
        ax.add_patch(Rectangle((x - .2, 10.3), .4, .4, fc="black"))
    ax.plot([1.0, 9.5], [10.5, 10.5], color=E.VIGA_EC, lw=3, zorder=0)
    A.cota(ax, (1.0, 10.5), (3.5, 10.5), 1.0, "mín. 2,50", fs=9, color=ACENTO)
    A.cota(ax, (3.5, 10.5), (9.5, 10.5), 1.0, "máx. 6,00", fs=9, color=ACENTO)
    ax.text(0.5, 8.9, "Las columnas NO se apean: continúan\nhasta la fundación.\nLas vigas SÍ pueden apoyar sobre vigas.",
            fontsize=10.5, va="top", color="#222", linespacing=1.5)
    # viga sobre viga
    ax.plot([1.0, 9.5], [4.0, 4.0], color=E.VIGA_EC, lw=4)
    ax.plot([5.2, 5.2], [4.0, 1.4], color="#e76f51", lw=4)
    ax.plot([1.0, 9.5], [1.4, 1.4], color=E.VIGA_EC, lw=4)
    for x, y in [(1, 4), (9.5, 4), (1, 1.4), (9.5, 1.4)]:
        ax.add_patch(Rectangle((x - .2, y - .2), .4, .4, fc="black"))
    ax.text(5.5, 2.7, "viga apoyada\nsobre vigas", fontsize=9, color="#e76f51", va="center")
    # losas
    ax.text(12.0, 13.0, "LOSAS", fontsize=13, weight="bold", color=ACENTO)
    _mini_losa(ax, 12.5, 7.3, 4.2, 3.4, "cruz", "Cruzada", "lado mayor / lado menor < 2\ntrabaja en 2 direcciones")
    _mini_losa(ax, 19.0, 7.3, 2.6, 5.4 * 0 + 3.4, "uni", "Unidireccional", "lado mayor / lado menor ≥ 2\ntrabaja en la luz corta")
    ax.text(21.0, 11.0, "", fontsize=1)
    _mini_losa(ax, 26.0, 7.6, 2.2, 2.8, "vol", "Voladizo", "se empotra en la losa\nvecina (misma dirección)")
    # nomenclatura
    ax.text(12.0, 3.6, "NOMENCLATURA", fontsize=13, weight="bold", color=ACENTO)
    ax.text(12.0, 2.9, "C = columna    V = viga (VT en techo)    L = losa (LT en techo)    LV = losa en voladizo\n"
                       "Numeración: de izquierda a derecha y de arriba hacia abajo.\n"
                       "Vigas: primero horizontales (arriba → abajo), después verticales (izquierda → derecha).",
            fontsize=10.5, va="top", color="#222", linespacing=1.6)


def esc_arq(fig, piso):
    ax = ax_plano(fig)
    P.base_arq(ax, piso)
    titulo_plano(ax, "PLANTA BAJA - arquitectura" if piso == "PB" else "PRIMER PISO - arquitectura")
    leyenda_arq(fig, piso)


def leyenda_arq(fig, piso):
    ax = fig.add_axes([0.842, 0.18, 0.153, 0.74])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.02, 0.01), 0.96, 0.98, boxstyle="round,pad=0.0,rounding_size=0.03", fc="white", ec="#adb5bd", lw=0.8))
    ax.text(0.5, 0.955, "PLANTA BAJA" if piso == "PB" else "PRIMER PISO", ha="center", fontsize=9, weight="bold", color=AZUL_OSC)
    if piso == "PB":
        t = ("Superficie cubierta PB:\n≈ 130 m²\n\nPatios externos:\n· jardín de frente 3,00 m\n· patio de fondo 6,00 m\n\n"
             "Patio interno:\n2,60 x 3,20 m\n\nLiving 6,00 x 6,80\nsin columnas interiores\n\nPleno junto al toilette\n\nEscalera en U\n(16 alzadas de 17,5 cm)")
    else:
        t = ("Superficie cubierta 1P:\n≈ 115 m²\n\nDoble altura 4,80 x 3,40\nsobre el living\n\nPasarela 1,20 m\n\n"
             "Balcón frente 1,20 m\nBalcón fondo 1,50 m\n\nLucarnas en baños 1 y 2\nTragaluz sobre escalera\n\n"
             "Baño 2 y dormitorio 1\nSOBRE el living")
    ax.text(0.08, 0.90, t, fontsize=7.8, va="top", color="#222", linespacing=1.35)


def esc_overlay(fig, marcas=False):
    ax = ax_plano(fig)
    A.dibujar_terreno(ax, "PB", alpha=0.5, etiquetas=False)
    A.dibujar_muros(ax, A.MUROS_PB, color="#8d99ae", alpha=0.9, aberturas=False)
    A.dibujar_muros(ax, A.MUROS_1P, color=ACENTO, alpha=0.55, aberturas=False, z=4)
    for (x1, y1, x2, y2) in A.BARANDAS_1P:
        ax.plot([x1, x2], [y1, y2], color=ACENTO, lw=1.0, alpha=0.6, zorder=4)
    A.dibujar_vacio(ax, (10.2, 3.2, 15, 6.6), "doble altura", color=ACENTO, alpha=0.8)
    A.dibujar_vacio(ax, (6.4, 0, 9, 3.2), "patio", color="#2d6a4f", alpha=0.8)
    A.dibujar_vacio(ax, (3.8, 6.6, 6.4, 10), "escalera", color="#495057", alpha=0.8)
    A.dibujar_pleno(ax)
    A.cotas_arquitectura(ax, "1P", alpha=0.5)
    titulo_plano(ax, "SUPERPOSICIÓN  PB (gris) + 1er PISO (rojo)")
    if marcas:
        for (x, y, n) in CONFLICTOS:
            P.marcador(ax, x, y, n)
    leyenda(fig)


def esc_estr(fig, e):
    ax = ax_plano(fig, recorte=True)
    hi = list(e.get("hi", [])) + list(e.get("hi2", []))
    P.plano_estructura(ax, e["nivel"], cols=e.get("cols"), vigas=e.get("vigas"), losas=e.get("losas"), hi=hi,
                       huecos=e.get("huecos"), ejes_hi=e.get("ejes_hi", False), vigas_mod=e.get("vigas_mod"))
    tit = "ESTRUCTURA SOBRE PLANTA BAJA (entrepiso, +3,00)" if e["nivel"] == "E" else "ESTRUCTURA SOBRE PRIMER PISO (techo, +6,00)"
    titulo_plano(ax, tit)
    for (x, y, n) in e.get("marcas", []):
        P.marcador(ax, x, y, n)
    leyenda(fig)


def esc_cols1p(fig):
    ax = ax_plano(fig, recorte=True)
    P.base_arq(ax, "1P", alpha=0.45, cotas=False)
    E.dibujar_ejes(ax, alpha=0.6)
    E.dibujar_columnas(ax, nombres=list(M.COLUMNAS), hi=list(M.COLUMNAS))
    titulo_plano(ax, "COLUMNAS SOBRE LA PLANTA DEL PRIMER PISO")
    leyenda(fig)


def esc_corte(fig):
    ax = fig.add_axes([0.005, 0.18, 0.99, 0.74])
    K.dibujar_cortes(ax)


def esc_final(fig):
    ax1 = fig.add_axes([0.0, 0.17, 0.5, 0.76])
    ax2 = fig.add_axes([0.5, 0.17, 0.5, 0.76])
    for ax, nv, V, L in [(ax1, "E", M.VIGAS_E, M.LOSAS_E), (ax2, "T", M.VIGAS_T, M.LOSAS_T)]:
        P.preparar_ax(ax)
        ax.set_xlim(-2.5, 18.5)
        ax.set_ylim(-2.6, 12.6)
        P.plano_estructura(ax, nv, cols=list(M.COLUMNAS), vigas=list(V), losas=list(L), cotas=False)
        ax.text(-2.3, 12.3, "ENTREPISO (s/ PB)" if nv == "E" else "TECHO (s/ 1er piso)", fontsize=11, weight="bold", color=AZUL_OSC)
    for (x, y, n) in CONFLICTOS:
        P.marcador(ax1, x, y, n, color="#2a9d8f", r=0.5)


def cuadro(i, paso, ruta):
    fig = plt.figure(figsize=(W, H), dpi=DPI)
    fig.patch.set_facecolor("white")
    e = paso["e"]
    t = e["tipo"]
    if t == "portada":
        esc_portada(fig)
    elif t == "reglas":
        esc_reglas(fig)
    elif t == "arq":
        esc_arq(fig, e["piso"])
    elif t == "overlay":
        esc_overlay(fig, e.get("marcas", False))
    elif t == "estr":
        esc_estr(fig, e)
    elif t == "cols1P":
        esc_cols1p(fig)
    elif t == "corte":
        esc_corte(fig)
    elif t == "final":
        esc_final(fig)
    encabezado(fig, i, len(PASOS), paso["t"])
    pie(fig, paso["p"])
    fig.savefig(ruta, dpi=DPI)
    plt.close(fig)


# ------------------------------------------------------------------ audio / video
def duracion(ruta):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", ruta],
                         capture_output=True, text=True, check=True).stdout
    return float(json.loads(out)["format"]["duration"])


def narrar(texto, ruta):
    if os.path.exists(ruta) and os.path.getsize(ruta) > 1000:
        return
    from gtts import gTTS
    crudo = ruta + ".raw.mp3"
    for intento in range(4):
        try:
            gTTS(texto, lang="es", tld="com.ar").save(crudo)
            break
        except Exception as ex:  # reintento ante cortes de red
            print("reintento gTTS", ex)
    # un poco más rápido y normalizado
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", crudo, "-af", "atempo=1.12,loudnorm=I=-16:TP=-1.5",
                    "-ar", "44100", "-ac", "1", ruta], check=True)
    os.remove(crudo)


def main():
    trabajo, salida = sys.argv[1], sys.argv[2]
    solo = "--solo-cuadros" in sys.argv
    os.makedirs(trabajo, exist_ok=True)
    segs = []
    for i, paso in enumerate(PASOS):
        png = os.path.join(trabajo, f"paso_{i:02d}.png")
        cuadro(i, paso, png)
        print("cuadro", i, paso["t"])
        if solo:
            continue
        mp3 = os.path.join(trabajo, f"paso_{i:02d}.mp3")
        narrar(paso["n"], mp3)
        d = duracion(mp3) + 1.0
        seg = os.path.join(trabajo, f"seg_{i:02d}.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "25", "-i", png, "-i", mp3,
                        "-af", "adelay=300|300,apad", "-t", f"{d:.2f}",
                        "-vf", "scale=1920:1080,format=yuv420p,fade=t=in:st=0:d=0.35",
                        "-c:v", "libx264", "-preset", "medium", "-tune", "stillimage", "-crf", "20", "-r", "25",
                        "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "1", seg], check=True)
        segs.append(seg)
    if solo:
        return
    lista = os.path.join(trabajo, "lista.txt")
    with open(lista, "w") as fh:
        for s in segs:
            fh.write(f"file '{os.path.abspath(s)}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy",
                    "-movflags", "+faststart", salida], check=True)
    print("video:", salida, f"{duracion(salida)/60:.1f} min")


if __name__ == "__main__":
    main()

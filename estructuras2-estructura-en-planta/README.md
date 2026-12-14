# Estructuras 2 – Diseño de una estructura en planta

Vivienda de dos plantas entre medianeras (lote 10,00 x 24,00 m), con la estructura de hormigón armado diseñada paso a paso.

Entregables (en `entregables/ESTRUCTURAS2_Diseno_Estructura_en_Planta/`):

- `Video_Diseno_Estructura_en_Planta.mp4`: video narrado (33 escenas) que explica cada decisión.
- `Planos_Diseno_Estructura_en_Planta_A3.pdf`: 8 láminas A3. Planos ANTES (PB, 1er piso, superposición con conflictos) y DESPUÉS (estructura del entrepiso y del techo a 1:100, cortes de la losa baja y planillas).

## Situaciones resueltas

1. **Living 6,00 x 6,80 sin columnas ni vigas a la vista**: losa baja (L3, L4) con vigas invertidas V3 y V11. V11 apoya sobre vigas.
2. **Doble altura y pasarela**: pasarela LV2 en voladizo desde V10, empotrada en L8.
3. **Cocina integrada** (8,60 m sin muros): columna C9 dentro de un tabique.
4. **Balcón frontal**: se agrega el tramo de V8 sobre la cochera para que L9 y L10 sean cruzadas y empotren LV1.
5. y 6. **Escalera con tragaluz y patio interno**: huecos enmarcados por las vigas de los ejes.
7. **Pleno y baños apilados**: vigas brochales V4 y VT3 apoyadas sobre vigas. Lucarnas resueltas con barras de refuerzo.
8. **Balcón trasero** LV3 en voladizo, sin columna apeada.
9. **Galería de 6,00 m**: es la luz máxima permitida.

Reglas que se respetan: columnas separadas entre 2,50 y 6,00 m y sin apeos; las vigas sí pueden apoyar sobre vigas. Una losa es cruzada si la relación entre sus lados es menor que 2 y unidireccional si es 2 o más.

## Regenerar

```bash
pip install matplotlib gTTS
python3 pdf.py salida.pdf
python3 video.py carpeta_trabajo salida.mp4   # necesita ffmpeg e internet para la voz
```

Archivos: `modelo.py` (ejes, columnas, vigas y losas), `arquitectura.py` (muros, locales y cotas), `estructura.py` (dibujo de la estructura), `corte.py` (cortes A-A y B-B), `planos.py` (composición), `guion.py` (narración), `video.py` y `pdf.py`.

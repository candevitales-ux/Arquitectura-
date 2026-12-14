"""Guion del video: cada paso tiene título, puntos clave (en pantalla), narración (voz) y escena."""
import modelo as M

FILA_D = ["C1", "C2", "C3", "C4", "C5"]
FILA_C = ["C6", "C7", "C8", "C9", "C10"]
FILA_B = ["C11", "C12", "C13", "C14", "C15"]
FILA_A = ["C16", "C17", "C18", "C19", "C20"]
TODAS = FILA_D + FILA_C + FILA_B + FILA_A

V_PER = ["V1", "V6", "V7", "V12", "V13"]
V_INT = ["V2", "V5", "V8", "V9", "V10"]
V_ALL = list(M.VIGAS_E)
L_NORM = ["L1", "L2", "L5", "L6", "L7", "L8", "L9", "L10", "L11"]
L_ALL = list(M.LOSAS_E)
VT_ALL = list(M.VIGAS_T)
LT_ALL = list(M.LOSAS_T)

CONFLICTOS = [
    (13.3, 8.3, 1), (9.6, 4.9, 2), (9.0, 6.6, 3), (-0.6, 1.6, 4),
    (5.1, 8.6, 5), (7.7, 1.6, 6), (6.1, 5.5, 7), (15.75, 8.6, 8), (12.0, 1.6, 9),
]

PASOS = [
    dict(t="Diseño de la estructura en planta",
         p=["Vivienda de 2 plantas entre medianeras - Hormigón armado",
            "Columnas, vigas y losas con numeración, cotas y dirección de armado",
            "Situaciones complicadas resueltas paso a paso"],
         e=dict(tipo="portada"),
         n="Hola. En este video vamos a diseñar, paso a paso, la estructura de hormigón armado en planta de una vivienda "
           "de dos niveles entre medianeras. Vamos a ubicar columnas, vigas y losas, con su numeración, sus cotas y la "
           "dirección de armado de cada losa. Y vamos a resolver varias situaciones complicadas: un living grande sin vigas "
           "a la vista, una doble altura con pasarela, balcones en voladizo, un patio interno, una escalera con tragaluz, "
           "baños con lucarnas y un pleno de instalaciones."),
    dict(t="Reglas de diseño que vamos a respetar",
         p=["Columnas: separación mínima 2,50 m y máxima 6,00 m",
            "Las columnas NO se apean: bajan continuas hasta la fundación. Las vigas SÍ pueden apoyar sobre vigas",
            "Losa cruzada si lado mayor / lado menor < 2 ; unidireccional si es 2 o más. Voladizo: se empotra en la losa vecina"],
         e=dict(tipo="reglas"),
         n="Primero, las reglas. Entre columnas tiene que haber como mínimo dos metros cincuenta y como máximo seis metros. "
           "Las columnas no se pueden apear: cada columna de la planta alta tiene que continuar en la planta baja hasta la fundación. "
           "En cambio las vigas sí se pueden apoyar sobre otras vigas, siempre que la viga que recibe la carga tenga sus propios apoyos. "
           "Para las losas, dividimos el lado mayor por el lado menor: si da menos de dos, la losa es cruzada y trabaja en las dos "
           "direcciones; si da dos o más, es unidireccional y trabaja en la dirección corta. Los voladizos se empotran en la losa "
           "vecina, que tiene que tener armadura en la misma dirección. La nomenclatura es: C para columnas, V para vigas, L para losas, "
           "y LV para losas en voladizo, numeradas de izquierda a derecha y de arriba hacia abajo."),
    dict(t="El proyecto: Planta Baja",
         p=["Lote 10,00 x 24,00 entre medianeras. Jardín de frente 3,00 m y patio de fondo 6,00 m",
            "Living-comedor 6,00 x 6,80 SIN columnas interiores. Patio interno 2,60 x 3,20",
            "Escalera en U, toilette con pleno, cocina integrada y galería semicubierta"],
         e=dict(tipo="arq", piso="PB"),
         n="Este es el proyecto. Es un lote de diez metros de frente por veinticuatro de fondo, entre medianeras, con la calle a la "
           "izquierda. Tenemos un jardín de frente de tres metros y un patio de fondo de seis metros, que son los patios externos. "
           "En planta baja entramos al hall; a un lado está la cochera y al otro un dormitorio. Siguiendo, un pasillo con el toilette "
           "y el pleno de instalaciones, la escalera en U y la cocina comedor integrada al living. El living mide seis por seis ochenta "
           "y no queremos ninguna columna en su interior. Al lado tenemos un patio interno de dos sesenta por tres veinte, que ilumina "
           "la cocina, y la galería semicubierta que da al fondo. Fíjense en las cotas: van de eje a eje, con las parciales y la total."),
    dict(t="El proyecto: Primer piso",
         p=["Doble altura sobre el living + pasarela que lleva al dormitorio principal",
            "Baño 2 y dormitorio 1 ENCIMA del living (muros que no coinciden con nada abajo)",
            "Balcón al frente (1,20) y al fondo (1,50), lucarnas en baños, tragaluz sobre escalera"],
         e=dict(tipo="arq", piso="1P"),
         n="En el primer piso, la escalera llega al hall. Al frente hay un estar íntimo, dos dormitorios y un balcón en voladizo de un "
           "metro veinte. El baño uno está justo arriba del toilette y comparte el pleno. Sobre el living hay una doble altura, y para "
           "llegar al dormitorio principal cruzamos una pasarela de un metro veinte que vuela sobre esa doble altura. Y acá aparece el "
           "problema más importante: el baño dos y el dormitorio uno están construidos encima del living, y sus muros no coinciden con "
           "ningún muro de la planta baja. Además, el dormitorio uno tiene un balcón trasero de un metro cincuenta. Los dos baños se "
           "iluminan y ventilan con lucarnas en el techo, y la escalera recibe luz por un tragaluz."),
    dict(t="Superponemos las dos plantas",
         p=["Gris = muros de planta baja ; rojo = muros del primer piso",
            "Donde los muros coinciden, tenemos lugar para columnas y vigas",
            "Donde NO coinciden aparecen los conflictos"],
         e=dict(tipo="overlay"),
         n="El primer paso del diseño estructural es superponer las dos plantas. En gris están los muros de planta baja y en rojo los "
           "del primer piso. Las columnas tienen que estar dentro de muros que existan en las dos plantas, o en esquinas donde no "
           "molesten, porque no las podemos apear. Las vigas conviene ubicarlas debajo de los muros de la planta alta, para que esos "
           "muros apoyen sobre algo firme. Mirando la superposición vemos que la medianera, el frente, el contrafrente y varios muros "
           "interiores coinciden. Pero también aparecen varios conflictos."),
    dict(t="Conflictos detectados",
         p=["1 Muros del 1er piso sobre el living   2 Doble altura y pasarela   3 Cocina integrada: 8,60 m sin columna",
            "4 Balcón frontal sobre la cochera   5 Escalera + tragaluz   6 Patio interno   7 Pleno y baños apilados",
            "8 Balcón trasero (sin columna en la punta)   9 Galería abierta de 6,00 m"],
         e=dict(tipo="overlay", marcas=True),
         n="Numeramos los conflictos. Uno: los muros del baño dos y del dormitorio uno quedan encima del living, y una viga normal "
           "colgaría a la vista en el techo del living. Dos: la doble altura no tiene losa y la pasarela tiene que llegar al dormitorio "
           "principal. Tres: la cocina está integrada al living, y sobre el eje C hay ocho metros sesenta sin muros: supera los seis metros. "
           "Cuatro: el balcón del frente vuela sobre la cochera. Cinco y seis: la escalera y el patio interno son huecos en la losa. "
           "Siete: el pleno atraviesa las losas. Ocho: el balcón trasero no puede tener una columna en la punta, porque no podemos "
           "apearla ni bajarla al patio. Y nueve: la galería es abierta y tiene seis metros de luz, justo el máximo."),
    dict(t="Paso 1: trama de ejes",
         p=["Ejes 1 a 5 (profundidad): 3,80 - 2,60 - 2,60 - 6,00",
            "Ejes A a D (ancho): 3,20 - 3,40 - 3,40",
            "Todas las distancias entre 2,50 y 6,00 m: la trama cumple"],
         e=dict(tipo="estr", nivel="E", cols=[], vigas=[], losas=[], ejes_hi=True, huecos=[]),
         n="Para ordenar todo trazamos una trama de ejes que sigue los muros que se repiten en las dos plantas. En la profundidad tenemos "
           "los ejes uno a cinco, separados tres ochenta, dos sesenta, dos sesenta y seis metros. En el ancho, los ejes A a D, separados "
           "tres veinte, tres cuarenta y tres cuarenta. Todas las distancias quedan entre dos cincuenta y seis metros, así que si ponemos "
           "columnas en los cruces de ejes, vamos a cumplir la norma. El tramo de seis metros, el del living, queda justo en el límite."),
    dict(t="Paso 2: columnas sobre la medianera superior (fila D)",
         p=["C1 a C5 dentro del muro medianero",
            "Separaciones: 3,80 - 2,60 - 2,60 - 6,00 m",
            "Se numeran de izquierda a derecha y de arriba hacia abajo"],
         e=dict(tipo="estr", nivel="E", cols=FILA_D, hi=FILA_D, vigas=[], losas=[], huecos=[]),
         n="Empezamos por las columnas. Las numeramos de izquierda a derecha y de arriba hacia abajo. En la fila D, sobre la medianera "
           "superior, ubicamos C uno, C dos, C tres, C cuatro y C cinco. Quedan dentro del muro medianero, en las esquinas del dormitorio "
           "de planta baja, de la escalera, de la cocina y del living. Las separaciones son tres ochenta, dos sesenta, dos sesenta y seis metros."),
    dict(t="Paso 3: fila C y la columna de la cocina (C9)",
         p=["C6 frente, C7 y C8 en esquinas de la escalera, C10 en el contrafrente",
            "Sin C9 quedarían 8,60 m entre C8 y C10: NO cumple el máximo de 6,00 m",
            "C9 (25x25) se integra al tabique de la cocina: el living queda libre"],
         e=dict(tipo="estr", nivel="E", cols=FILA_D + FILA_C, hi=FILA_C, vigas=[], losas=[], huecos=[], marcas=[(9.0, 6.6, 3)]),
         n="Segunda fila, el eje C. C seis va en el frente, C siete y C ocho en las esquinas de la escalera, y C diez en el contrafrente. "
           "Acá aparece el conflicto tres: entre C ocho y C diez hay ocho metros sesenta, y el máximo es seis. Necesitamos una columna "
           "intermedia. La única posición que no cae dentro del living es justo en el límite entre la cocina y el living: C nueve. "
           "La resolvemos incorporándola a un tabique corto que separa la cocina del living, junto a la isla. Así el living queda sin "
           "columnas y la distancia queda en dos sesenta y seis metros."),
    dict(t="Paso 4: fila B",
         p=["C11 en el frente, entre el portón y la puerta de acceso",
            "C14: esquina patio / galería / cocina / living",
            "C15: esquina de la galería y del ventanal de doble altura"],
         e=dict(tipo="estr", nivel="E", cols=FILA_D + FILA_C + FILA_B, hi=FILA_B, vigas=[], losas=[], huecos=[]),
         n="Fila B. C once queda en el frente, en el macizo entre el portón de la cochera y la puerta de entrada. C doce y C trece "
           "quedan en las esquinas del toilette y del patio interno. C catorce está en el encuentro del patio, la galería, la cocina y el "
           "living, y C quince en el contrafrente, en la esquina de la galería y del gran ventanal de doble altura."),
    dict(t="Paso 5: fila A (medianera inferior)",
         p=["C16 a C20 dentro de la medianera",
            "Galería abierta: C19 a C20 = 6,00 m (en el límite, cumple)",
            "Total: 20 columnas, todas en cruces de ejes"],
         e=dict(tipo="estr", nivel="E", cols=TODAS, hi=FILA_A, vigas=[], losas=[], huecos=[], marcas=[(12.0, 1.6, 9)]),
         n="Por último la fila A, sobre la medianera inferior: C dieciséis a C veinte. La galería es abierta y no tiene muros, pero sus "
           "columnas quedan sobre la medianera y en la esquina del contrafrente, a seis metros. Es el máximo permitido, así que cumple. "
           "En total tenemos veinte columnas, todas en cruces de ejes."),
    dict(t="Verificación: las columnas NO se apean",
         p=["Las 20 columnas suben al primer piso dentro de muros o esquinas",
            "No aparece ninguna columna nueva arriba: no hace falta apear",
            "El balcón trasero y la pasarela se resuelven en voladizo, sin columnas en la punta"],
         e=dict(tipo="cols1P"),
         n="Antes de seguir verificamos la planta alta. Ponemos las mismas veinte columnas sobre el primer piso y comprobamos que todas "
           "caen dentro de muros o en esquinas: la medianera, el frente, el contrafrente, el baño, el hall. C nueve queda en la esquina "
           "del pasillo. No necesitamos ninguna columna que nazca en el primer piso, así que no hay que apear nada. Por eso el balcón "
           "trasero y la pasarela no van a llevar columnas en la punta: los vamos a resolver en voladizo."),
    dict(t="Paso 6: vigas perimetrales (entrepiso)",
         p=["V1 y V6 sobre medianeras, V7 en el frente",
            "V12 y V13 en el contrafrente",
            "Entre C15 y C10 NO hay viga: ventanal de doble altura libre"],
         e=dict(tipo="estr", nivel="E", cols=TODAS, vigas=V_PER, hi=V_PER, losas=[], huecos=[]),
         n="Ahora las vigas del entrepiso, es decir, las que sostienen la losa que está sobre la planta baja. Empezamos por el perímetro: "
           "V uno y V seis sobre las medianeras, V siete en el frente, y en el contrafrente V doce y V trece. Fíjense que entre C quince "
           "y C diez no ponemos viga a la altura del entrepiso, porque ahí está el ventanal de doble altura y no hay losa que sostener. "
           "Las vigas se numeran como las columnas: primero las horizontales de arriba hacia abajo y después las verticales de izquierda a derecha."),
    dict(t="Paso 7: vigas sobre los ejes interiores",
         p=["V2 (eje C) y V5 (eje B) - horizontales",
            "V8, V9 y V10 (ejes 2, 3 y 4) - verticales",
            "Todas apoyan en columnas y van debajo de muros del primer piso"],
         e=dict(tipo="estr", nivel="E", cols=TODAS, vigas=V_PER + V_INT, hi=V_INT, losas=[], huecos=[]),
         n="Seguimos con los ejes interiores. V dos corre por el eje C desde el frente hasta C nueve, y V cinco por el eje B de punta a punta. "
           "Las verticales son V ocho, V nueve y V diez. Todas apoyan en columnas y quedan debajo de muros del primer piso, así que además "
           "de dividir las losas, reciben el peso de esos muros. V diez es importante: va a ser el empotramiento de la pasarela."),
    dict(t="Paso 8: huecos de escalera y patio interno",
         p=["Escalera: hueco enmarcado por V1, V2, V8 y V9 (no hacen falta vigas nuevas)",
            "La losa de escalera apoya en la base, en V1 (descanso) y en V2 (llegada)",
            "Patio interno: enmarcado por V5, V6, V9 y V10"],
         e=dict(tipo="estr", nivel="E", cols=TODAS, vigas=V_PER + V_INT, hi=["V1", "V2", "V8", "V9", "V5", "V6", "V10"],
                losas=[], huecos=["escalera", "patio"], marcas=[(5.1, 8.6, 5), (7.7, 1.6, 6)]),
         n="Los conflictos cinco y seis: los huecos. Como diseñamos la trama siguiendo los muros, el hueco de la escalera queda enmarcado por "
           "V uno, V dos, V ocho y V nueve, sin agregar ninguna viga. La escalera es una losa quebrada: arranca en su base, el descanso "
           "apoya sobre V uno en la medianera y la llegada apoya en V dos. El patio interno, que es un vacío en las dos plantas, queda "
           "rodeado por V cinco, V seis, V nueve y V diez."),
    dict(t="Paso 9: pleno y viga brochal V4 (viga sobre viga)",
         p=["Baño 1 justo encima del toilette: comparten el pleno",
            "V4 (15x30) apoya en V8 y V9: viga sobre viga (permitido)",
            "El pleno queda pegado a V4 y a V2; sus otros bordes llevan barras de refuerzo"],
         e=dict(tipo="estr", nivel="E", cols=TODAS, vigas=V_PER + V_INT + ["V4"], hi=["V4"], losas=["L6", "L7"], hi2=["L6", "L7"],
                huecos=["escalera", "patio"], marcas=[(6.1, 5.5, 7)]),
         n="Conflicto siete, el pleno. El baño uno está exactamente encima del toilette y los dos descargan en el mismo pleno. Debajo del "
           "muro entre el baño y el hall colocamos una viga brochal, V cuatro, de quince por treinta. No apoya en columnas sino en las vigas "
           "V ocho y V nueve: es una viga sobre viga, que está permitido. Así el pleno queda pegado a V cuatro y a V dos, con dos lados "
           "apoyados, y en los otros dos bordes del hueco colocamos barras de refuerzo. Quedan dos losas chicas: L seis y L siete."),
    dict(t="Paso 10: el problema del living",
         p=["Los muros del baño 2 y del dormitorio 1 necesitan vigas debajo",
            "Con losa normal, V3 y V11 colgarían 40 a 55 cm dentro del living",
            "No se puede poner columna en el living: ¿cómo se resuelve?"],
         e=dict(tipo="estr", nivel="E", cols=TODAS, vigas=V_PER + V_INT + ["V4", "V3", "V11"], hi=["V3", "V11"],
                vigas_mod={"V3": {"tipo": "normal"}, "V11": {"tipo": "normal"}}, losas=[], huecos=["escalera", "patio", "doble altura"],
                marcas=[(13.3, 8.3, 1)]),
         n="Ahora el problema más difícil, el conflicto uno. Arriba del living están el baño dos y el dormitorio uno. Sus muros necesitan "
           "una viga debajo: V tres, sobre el eje C, que además es el borde de la doble altura, y V once, debajo del muro entre el baño y "
           "el dormitorio. Si las hacemos como vigas normales, colgadas, V tres tendría cincuenta y cinco centímetros de altura y V once "
           "cuarenta, y las dos cruzarían el techo del living, a la vista. Y una columna en el medio del living no está permitida."),
    dict(t="La solución: LOSA BAJA con vigas invertidas",
         p=["Losa baja: la losa se apoya en la parte INFERIOR de la viga, la viga sobresale hacia arriba",
            "La viga queda oculta en el relleno del piso y bajo los muros: cielorraso del living plano",
            "El relleno aloja los desagües del baño 2"],
         e=dict(tipo="corte"),
         n="La solución es la losa baja. En una losa normal, la losa está arriba y la viga cuelga por debajo. En una losa baja es al revés: "
           "la losa se apoya en la parte inferior de las vigas, que quedan invertidas, sobresaliendo hacia arriba. En el corte A A se ve "
           "cómo V once queda escondida dentro del relleno del contrapiso, enrasada con el piso del primer piso, y el cielorraso del "
           "living queda totalmente plano. Además, ese relleno de casi treinta centímetros nos sirve para pasar los desagües del baño dos "
           "sin que cuelguen sobre el living. En el corte B B, V tres sobresale apenas diez centímetros sobre el piso y funciona como "
           "zócalo de la baranda de la doble altura."),
    dict(t="Paso 11: V3 y V11 invertidas, losas bajas L3 y L4",
         p=["V3 (20x55) invertida entre C9 y C10, borde de la doble altura",
            "V11 (20x40) invertida, apoyada sobre V3 y V1: viga sobre viga",
            "L3 y L4 = losas bajas cruzadas (2,60x3,40 y 3,40x3,40)"],
         e=dict(tipo="estr", nivel="E", cols=TODAS, vigas=V_PER + V_INT + ["V4", "V3", "V11"], hi=["V3", "V11", "L3", "L4"],
                losas=["L6", "L7", "L3", "L4"], huecos=["escalera", "patio", "doble altura"]),
         n="Volvemos a la planta. Dibujamos V tres y V once invertidas, con línea de trazos porque en la planta de estructura quedan por "
           "encima de la losa. V tres va de C nueve a C diez con seis metros de luz, y V once no tiene columnas: apoya sobre V tres y sobre "
           "V uno, otra vez viga sobre viga. Las losas L tres y L cuatro son losas bajas, y las marcamos con un rayado. Las dos son cruzadas: "
           "tres cuarenta dividido dos sesenta da uno coma tres, y la otra es cuadrada."),
    dict(t="Paso 12: doble altura y pasarela en voladizo (LV2)",
         p=["En la doble altura no hay losa: sus bordes son V3, V5 y la pasarela",
            "LV2: voladizo de 1,20 m desde V10, empotrado en L8 (contrapeso)",
            "Sin vigas sobre el living y sin columna en la punta"],
         e=dict(tipo="estr", nivel="E", cols=TODAS, vigas=V_PER + V_INT + ["V4", "V3", "V11"], hi=["LV2", "L8", "V10"],
                losas=["L6", "L7", "L3", "L4", "L8", "LV2"], huecos=["escalera", "patio", "doble altura"], marcas=[(9.6, 4.9, 2)]),
         n="Conflicto dos. En la doble altura no hay losa, y sus bordes son V tres, V cinco y el borde de la pasarela. Para la pasarela no "
           "queremos una viga que cruce el living ni una columna en la punta. Entonces la hacemos en voladizo: L V dos vuela un metro "
           "veinte desde V diez. Para que funcione, la armadura superior del voladizo se ancla en la losa vecina, L ocho, que está del "
           "otro lado de V diez y actúa como contrapeso. Por eso L ocho tiene que tener armadura en esa misma dirección; es cruzada, así que la tiene."),
    dict(t="Paso 13: balcón frontal (LV1) y la viga V8 sobre la cochera",
         p=["Sin V8 en la cochera: losa de 6,40 x 3,20 -> relación 2,0 -> unidireccional en el sentido equivocado",
            "Agregamos el tramo A-B de V8: L9 y L10 quedan cruzadas",
            "LV1 vuela 1,20 m desde V7, empotrado en L9 y L5"],
         e=dict(tipo="estr", nivel="E", cols=TODAS, vigas=V_PER + V_INT + ["V4", "V3", "V11"], hi=["V8", "LV1", "L9", "L10", "L5"],
                losas=["L6", "L7", "L3", "L4", "L8", "LV2", "LV1", "L9", "L10", "L5"], huecos=["escalera", "patio", "doble altura"],
                marcas=[(-0.6, 1.6, 4)]),
         n="Conflicto cuatro, el balcón del frente. L V uno vuela un metro veinte desde V siete y se tiene que empotrar en las losas de "
           "adentro. Pero si la cochera tuviera una sola losa de seis cuarenta por tres veinte, la relación da dos: sería unidireccional "
           "y trabajaría en la dirección corta, paralela al frente. Su armadura principal no podría anclar el voladizo. La solución es "
           "agregar el tramo de V ocho sobre la cochera, que apoya en C diecisiete y C doce. En la cochera una viga a la vista no molesta. "
           "Así L nueve y L diez quedan cruzadas y el balcón se empotra en L nueve y en L cinco."),
    dict(t="Paso 14: balcón trasero (LV3) en losa baja",
         p=["LV3 vuela 1,50 m desde V13; no lleva columna en la punta (no se apea)",
            "Se empotra en L4 (losa baja, misma dirección)",
            "Al estar más bajo, el balcón queda 12 cm por debajo del piso interior: corta el agua"],
         e=dict(tipo="estr", nivel="E", cols=TODAS, vigas=V_PER + V_INT + ["V4", "V3", "V11"], hi=["LV3", "V13", "L4"],
                losas=["L6", "L7", "L3", "L4", "L8", "LV2", "LV1", "L9", "L10", "L5", "LV3"], huecos=["escalera", "patio", "doble altura"],
                marcas=[(15.75, 8.6, 8)]),
         n="Conflicto ocho, el balcón trasero. No le podemos poner una columna en la punta, porque nacería en el aire, en el patio de fondo, "
           "y no la podemos apear. Entonces es un voladizo, L V tres, de un metro cincuenta desde V trece, empotrado en L cuatro. Como L "
           "cuatro es losa baja, el balcón continúa a ese nivel más bajo: eso nos da el desnivel que necesita un balcón exterior para que "
           "el agua no entre al dormitorio."),
    dict(t="Paso 15: losas y dirección de armado",
         p=["Relación lado mayor / lado menor: todas < 2 -> cruzadas (flecha doble en cruz)",
            "L11 (galería): 6,00 / 3,20 = 1,88 -> cruzada, cerca del límite",
            "Voladizos LV1, LV2, LV3: flecha desde el apoyo hacia el borde libre"],
         e=dict(tipo="estr", nivel="E", cols=TODAS, vigas=V_ALL, losas=L_ALL, hi=["L1", "L2", "L5", "L8", "L9", "L10", "L11"],
                huecos=["escalera", "patio", "doble altura"]),
         n="Completamos las losas. Para cada una dividimos el lado mayor por el menor. L uno, tres ochenta por tres cuarenta: uno coma doce, "
           "cruzada. L dos, tres cuarenta por dos sesenta: uno coma treinta, cruzada. L once, la de la galería, seis por tres veinte: uno "
           "coma ochenta y ocho, sigue siendo cruzada pero cerca del límite. En este entrepiso todas las losas apoyadas son cruzadas, y "
           "las dibujamos con dos flechas dobles en cruz. Los voladizos llevan una flecha desde el apoyo hacia el borde libre, y una línea "
           "gruesa en el borde empotrado."),
    dict(t="Paso 16: predimensionado",
         p=["Losas cruzadas: h = luz menor / 40 (mínimo 10-12 cm)  |  voladizos: h = L / 10 (12 y 15 cm)",
            "Vigas: h = L / 10 a L / 12 -> 20x40 ; tramos de 6,00 m -> 20x55",
            "Columnas: 20x20 mínimo ; C9, C10 y C15 de 25x25 (más carga y mayor altura libre)"],
         e=dict(tipo="estr", nivel="E", cols=TODAS, vigas=V_ALL, losas=L_ALL, hi=[], huecos=["escalera", "patio", "doble altura"]),
         n="Un predimensionado rápido. Losas cruzadas: altura igual a la luz menor dividida cuarenta, con un mínimo de diez a doce "
           "centímetros. Voladizos: la luz dividida diez, o sea doce centímetros para un metro veinte y quince para un metro cincuenta. "
           "Vigas: la luz dividida diez a doce, así que veinte por cuarenta en general, y veinte por cincuenta y cinco en los tramos de "
           "seis metros. Columnas de veinte por veinte, salvo C nueve, C diez y C quince, que reciben más carga o tienen más altura libre "
           "por la doble altura, y las llevamos a veinticinco por veinticinco."),
    dict(t="Planta de estructura sobre Planta Baja (entrepiso) - completa",
         p=["20 columnas, 13 vigas (2 invertidas, 2 apoyadas sobre vigas), 11 losas + 3 voladizos",
            "Living sin columnas y sin vigas a la vista",
            "Cotas entre ejes, parciales y totales"],
         e=dict(tipo="estr", nivel="E", cols=TODAS, vigas=V_ALL, losas=L_ALL, hi=[], huecos=["escalera", "patio", "doble altura"]),
         n="Esta es la planta de estructura del entrepiso terminada: veinte columnas, trece vigas, de las cuales dos son invertidas y dos "
           "apoyan sobre otras vigas, once losas y tres voladizos, con todas sus cotas. El living queda sin columnas y sin vigas a la vista."),
    dict(t="Techo: las columnas continúan",
         p=["Las mismas 20 columnas llegan al techo",
            "Arriba del techo no hay locales: no hacen falta vigas invertidas ni losas bajas",
            "Nuevos huecos: tragaluz, lucarnas y salida del pleno"],
         e=dict(tipo="estr", nivel="T", cols=TODAS, hi=TODAS, vigas=[], losas=[], huecos=[]),
         n="Pasamos a la losa de techo, sobre el primer piso. Las veinte columnas siguen hasta arriba con la misma numeración. Como sobre "
           "el techo no hay locales ni muros, no necesitamos vigas invertidas ni losas bajas: todas las vigas pueden colgar. Pero aparecen "
           "huecos nuevos: el tragaluz, las lucarnas de los baños y la salida del pleno."),
    dict(t="Paso 17: vigas de techo",
         p=["VT1, VT2, VT4, VT5 horizontales ; VT6 a VT10 verticales",
            "VT10 completa: es el dintel del ventanal de doble altura",
            "VT7 sin tramo A-B: la losa del dormitorio 2 (LT9) no tiene voladizo"],
         e=dict(tipo="estr", nivel="T", cols=TODAS, vigas=VT_ALL, hi=["VT10", "VT7"], losas=[], huecos=[]),
         n="Las vigas de techo se llaman V T. Horizontales: V T uno, dos, cuatro y cinco. Verticales: V T seis a V T diez. Hay dos "
           "diferencias con el entrepiso. V T diez ahora va completa en el contrafrente, porque es el dintel que cierra arriba el ventanal "
           "de doble altura. Y V T siete no tiene el tramo sobre el dormitorio dos: en el techo no hay balcón que empotrar, así que no lo necesitamos."),
    dict(t="Paso 18: tragaluz sobre la escalera",
         p=["El tragaluz ocupa el paño de la escalera",
            "Queda enmarcado por VT1, VT2, VT7 y VT8: sin vigas nuevas",
            "Ilumina la escalera y el hall en las dos plantas"],
         e=dict(tipo="estr", nivel="T", cols=TODAS, vigas=VT_ALL, hi=["VT1", "VT2", "VT7", "VT8"], losas=[], huecos=["tragaluz", "patio"]),
         n="El tragaluz va sobre la escalera. Como el hueco de la escalera ya estaba entre ejes, el tragaluz queda enmarcado por V T uno, "
           "V T dos, V T siete y V T ocho, sin agregar ninguna viga. La luz entra por arriba y baja por el hueco de la escalera hasta la planta baja."),
    dict(t="Paso 19: lucarnas en los baños y pleno",
         p=["Lucarna baño 1 (0,80 x 0,80) en LT6 ; lucarna baño 2 en LT3",
            "Huecos chicos (< 1 m): sin vigas, con barras de refuerzo alrededor",
            "VT3 brochal (viga sobre viga): borde del pleno que sale al techo"],
         e=dict(tipo="estr", nivel="T", cols=TODAS, vigas=VT_ALL, hi=["VT3", "LT6", "LT3", "LT5"], losas=["LT3", "LT5", "LT6"],
                huecos=["tragaluz", "patio"]),
         n="Las lucarnas de los baños. Son huecos chicos, de ochenta por ochenta centímetros, así que no necesitan vigas: se resuelven "
           "cortando la armadura y colocando barras de refuerzo alrededor del hueco, que vemos con línea de trazos. La lucarna del baño "
           "uno está en L T seis y la del baño dos en L T tres. El pleno sigue hasta el techo para ventilar, y su borde vuelve a ser la viga "
           "brochal V T tres, apoyada sobre V T siete y V T ocho."),
    dict(t="Paso 20: losas de techo",
         p=["LT9 (dormitorio 2): 6,40 / 3,20 = 2,0 -> UNIDIRECCIONAL, trabaja en la luz de 3,20",
            "LT3, LT8 y LT10: 6,00 de largo, relación 1,76 y 1,88 -> cruzadas",
            "LT8 cubre la doble altura y la pasarela"],
         e=dict(tipo="estr", nivel="T", cols=TODAS, vigas=VT_ALL, hi=["LT9", "LT8"], losas=[k for k in LT_ALL if k != "LTV1"],
                huecos=["tragaluz", "patio"]),
         n="Las losas de techo. La más interesante es L T nueve, sobre el dormitorio dos: mide seis cuarenta por tres veinte, la relación da "
           "exactamente dos, así que es unidireccional. La dibujamos con una sola flecha doble, en la dirección corta, apoyada en V T cuatro "
           "y V T cinco. Las losas de seis metros, L T tres, L T ocho y L T diez, tienen relaciones de uno coma setenta y seis y uno coma "
           "ochenta y ocho: son cruzadas. L T ocho cubre la doble altura y la pasarela."),
    dict(t="Paso 21: alero en voladizo (LTV1)",
         p=["Alero de 0,80 m sobre la ventana del dormitorio principal",
            "Voladizo desde VT10, empotrado en LT10 (cruzada)",
            "h = 0,80 / 10 -> 10 cm (mínimo constructivo)"],
         e=dict(tipo="estr", nivel="T", cols=TODAS, vigas=VT_ALL, hi=["LTV1"], losas=LT_ALL, huecos=["tragaluz", "patio"]),
         n="Agregamos un último voladizo: el alero del dormitorio principal, L T V uno, de ochenta centímetros, que protege la ventana del sol "
           "de la tarde. Sale de V T diez y se empotra en L T diez, que es cruzada. Su espesor, ochenta dividido diez, da ocho centímetros, "
           "y usamos el mínimo constructivo de diez."),
    dict(t="Planta de estructura sobre Primer Piso (techo) - completa",
         p=["20 columnas continuas, 10 vigas (1 brochal), 10 losas + 1 alero",
            "Tragaluz, 2 lucarnas y salida de pleno resueltos",
            "Una losa unidireccional (LT9), el resto cruzadas"],
         e=dict(tipo="estr", nivel="T", cols=TODAS, vigas=VT_ALL, losas=LT_ALL, hi=[], huecos=["tragaluz", "patio"]),
         n="Y esta es la planta de estructura del techo completa: las mismas veinte columnas, diez vigas, diez losas y el alero, con el "
           "tragaluz, las dos lucarnas y la salida del pleno resueltos."),
    dict(t="Resumen: cómo resolvimos cada conflicto",
         p=["1 Living: LOSA BAJA + vigas invertidas V3 y V11   2 Pasarela en voladizo LV2   3 Columna C9 en tabique",
            "4 Tramo de V8 en la cochera   5-6 Huecos entre ejes   7 Brochal V4 / VT3 (viga sobre viga)",
            "8 Balcón LV3 en voladizo (sin apear)   9 Galería a 6,00 m: en el límite"],
         e=dict(tipo="final"),
         n="Repasemos. El living se resolvió con losa baja y vigas invertidas. La doble altura, con una pasarela en voladizo. La distancia "
           "excesiva del eje C, con la columna C nueve integrada a un tabique. El balcón del frente, agregando un tramo de viga en la cochera "
           "para que las losas sean cruzadas. Los huecos de escalera, patio y tragaluz quedaron entre ejes, el pleno con vigas brochales "
           "apoyadas sobre vigas, el balcón trasero en voladizo sin apear columnas, y todas las columnas entre dos cincuenta y seis metros. "
           "Los planos antes y después de resolver la estructura están en el PDF que acompaña este video. ¡Gracias!"),
]

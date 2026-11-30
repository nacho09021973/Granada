# 0044 — Contraste de la planta y la sección del modelo 0043

30 de noviembre de 2026. Se examinó si la diferencia entre el alzado de la visita y la sección de Almagro permite bajar las hiladas conservando sus posiciones horizontales. La condición previa era poder reconocer esas posiciones en la ortofoto. En el cuerpo de la cúpula, varios giros de control dan tanta o más coincidencia con la foto que las juntas en su posición registrada. La corrección de altura por radio queda abierta.

## Planta

La fuente es Antonio Almagro, AA-415_23, p. 1, enero de 2021. Se extrajeron de nuevo las dos imágenes de esa página y se comprobó su identidad con los JPEG locales por SHA-256. Los 10 m de la barra ocupan 9449 unidades del dibujo. La planta de 4083 × 4054 px ocupa 8166 × 8107 unidades. Esto da **472,45 px/m en horizontal y 472,51 en vertical**. Se conservó el centro de registro (2048, 2035) y la orientación del paño 00, con +Y hacia arriba en la foto. [Lámina fuente, p. 1](../AA-415_23.pdf).

Se proyectaron rayos verticales desde la sala sobre el GLB de la visita a intervalos de 1 cm. Cuando dos rayos vecinos alcanzan por primera vez hiladas de distinto número, su punto medio aproxima la junta vista en planta. La medida excluye los cambios que dan a una abertura, a un cierre o al tambor. Para cada junta se midió el gradiente de luminosidad de la foto en su posición y en ocho posiciones de control. Cuatro giros conservan el radio y cuatro desplazamientos radiales conservan el ángulo. Se repitió la lectura con rayos cada 2 cm y con dos escalas de suavizado de la foto. [Proyección del GLB](../../scripts/planta_glb.py) · [Medición sobre la foto](../../scripts/contrastar_planta_glb.py).

En el **cuerpo**, entre 0,9 y 2,7 m de radio, se obtuvieron los siguientes valores medios. Un valor mayor indica un cambio de luminosidad más fuerte en la foto. Las cifras se comparan dentro de cada fila. Las columnas de control dan el mínimo y el máximo de sus cuatro posiciones.

| Paso de rayos | Suavizado | Puntos de junta | Posición registrada | Giros ±11,25° y ±22,5° | Desplazamientos ±5 y ±10 cm |
|---|---|---:|---:|---:|---:|
| 1 cm | 1 cm | 28 722 | 10,70 | 10,91–10,98 | 10,47–11,37 |
| 1 cm | 2 cm | 28 722 | 5,28 | 5,24–5,40 | 5,12–5,52 |
| 2 cm | 1 cm | 14 810 | 10,65 | 10,90–10,98 | 10,47–11,30 |
| 2 cm | 2 cm | 14 810 | 5,26 | 5,23–5,38 | 5,12–5,51 |

En las cuatro lecturas, el giro de +11,25° da más señal que la posición registrada. También la da el desplazamiento de 10 cm hacia el centro, donde la textura de la foto puede ser distinta. La fotometría mezcla juntas, pigmento y sombra. Estos controles impiden elegir la posición actual con este criterio y tampoco determinan un nuevo giro o radio. En el centro, a 2 cm de suavizado, la posición registrada sí supera a los controles con ambos pasos de rayos. La lámina permite examinar por separado el relieve del modelo y las juntas superpuestas. [Medidas por zona](../../datos/contraste_planta_glb_0043.json) · [Comparación visual local](../../renders/previas/0044/contraste_planta.png).

Como control del registro se tomaron los centros de las superficies visibles de los 16 cupulines exteriores. En los 16, el disco de la foto de radio 30 px es más oscuro que ambos discos girados ±11,25° al mismo radio. Las medianas de los 16 valores son 76,5 en los cupulines, 150,5 en el giro negativo y 151 en el positivo (escala 0–255). La órbita exterior se ajustó originalmente con esta misma ortofoto. Esta coincidencia permite comprobar escala y fase de esa órbita. [Medición original](../../scripts/medir_cupulines.py).

## Sección

En el registro del alzado, z = 0 corresponde a la fila 2140. La fila 0 está a **+4,529 m**. Al pedir el perfil hasta +5,6 m, el generador anterior accedía con filas negativas al final del recorte que incluía el tambor. Se sustituyeron por valores ausentes las 127 muestras fuera de imagen en cada combinación de lado y umbral. Las muestras dentro del JPEG coinciden con las del archivo anterior. Se retira la extrapolación anterior a toda la cúpula. [Perfil corregido](../../datos/vuelo_seccion_cupula.json) · [Lámina de las dos siluetas](../../renders/previas/0044/vuelo_seccion_cupula.png).

El vuelo es la distancia horizontal desde el muro hacia dentro. A una misma altura se restó el vuelo del GLB al de la sección, tomando ambos lados y los tres umbrales de lectura. A +0,5 m la diferencia está entre **0,31 y 0,38 m**. A +2 m está entre **0,88 y 0,94 m**, y a +4 m entre **0,51 y 0,59 m**. El archivo contiene las nueve cotas de medio en medio metro. El intervalo recoge la dispersión entre lecturas de la silueta. Quedan abiertas la correspondencia de las piezas y la elección del plano de corte.

La lectura a +2 m se repitió cortando directamente las aristas de los triángulos del GLB y leyendo la fila correspondiente del JPEG. Ambos extremos del intervalo concuerdan a menos de 1 cm con el procedimiento del render lateral. El GLB comprobado tiene SHA-256 descomprimido `13dc0cdc5940724f7d867ee8b492992b594466c1dd550d3167c88b618c8221d0`. [Control de aristas y píxeles](../../tests/test_contraste_planta_seccion.py).

## Reproducción

Desde la raíz del repositorio, con Blender 4.5, el entorno Python del proyecto y las dos imágenes locales de AA-415_23.

```bash
blender -b -t 2 --python-exit-code 1 -P scripts/planta_glb.py
.venv/bin/python scripts/contrastar_planta_glb.py
.venv/bin/python scripts/medir_vuelo_seccion.py --hasta 5.6 --vuelo-max 4.0 --modelo datos/vuelo_modelo_silueta_cupula_0043.json --salida datos/vuelo_seccion_cupula.json --previa renders/previas/0044/vuelo_seccion_cupula.png
.venv/bin/python -m pytest -q tests/test_contraste_planta_seccion.py
```

El primer comando regenera el muestreo de primeros impactos. Para regenerar también la silueta lateral del GLB se usa `scripts/silueta_glb_seccion.py` con `--hasta 5.6 --salida datos/vuelo_modelo_silueta_cupula_0043.json --sufijo _cupula_0043` después del separador `--` de Blender.

# 0045 — Ensayo de corrección global de altura sobre una copia del GLB

30 de noviembre de 2026. Tras 0044 se descartó buscar juntas homólogas en el cuerpo. En un sector del paño 00, entre 0,8 y 2,8 m de radio, la ortofoto muestra una retícula de rombos y estrellas, y las juntas del GLB son curvas casi concéntricas. Se pidió la opción 3: corregir la altura de toda la cúpula en una copia y ver qué mejora y qué se estropea. **La visita sigue en 0043.** Ninguna de las dos variantes se aplica.

[Script](../../scripts/ajustar_altura_por_vuelo.py) · [Informe por vuelo](../../datos/ensayo_altura_por_vuelo.json) · [Informe por cota](../../datos/ensayo_altura_por_cota.json)

## Método

Entrada: GLB de la visita 0043 (SHA-256 descomprimido `13dc0cdc…`), silueta de la sección y silueta del GLB de 0044. Las dos siluetas se hacen monótonas y se promedian los dos lados y los tres umbrales. Se mueven el campo, los cupulines, los cierres y los frentes y adarajas del cupulín 00. No se mueven la sala, el tambor, las adarajas de los vanos ni los apoyos del paño 00.

- **Por vuelo.** Cada vértice baja dz(v) = Zs(v) − Zm(v), donde v es su distancia al muro más cercano del octógono (paño 00 en +x, normales a 45°·k). Entre 0,3205 m (borde de la cornisa) y 0,45 m, dz crece linealmente desde cero. Para r < 0,52 m, donde termina la silueta del GLB, dz pasa linealmente al valor que lleva la clave a +4,529 m.
- **Por cota.** Cada altura se reasigna z' = g(z) = Zs(Vm(z)): la cota de la sección con el mismo vuelo que la silueta del GLB a esa altura. g es monótona, así que las hiladas conservan su orden y su planta. Por debajo de 0,21 m, g(z) = z: la hilada 01 comparte vértices con los apoyos fijos hasta 0,203 m. Encima, g no crece menos de 0,3 veces lo que crece z. Se suaviza con σ = 0,10 m. Desde +4,275 m sube linealmente hasta la clave a +4,529 m.

La clave a +4,529 m es el borde superior de la lámina. Es una cota inferior y no está medida [UNVERIFIED]. La pendiente mínima de 0,3 y la base de 0,21 m son parámetros elegidos, no medidos.

En la primera pasada por vuelo las normales del octógono estaban giradas 22,5°. Se corrigió antes de tomar las cifras de abajo.

## Resultados

Silueta de cada copia con `silueta_glb_seccion.py` y comparación con `medir_vuelo_seccion.py`, igual que en 0044. Se da la sección menos el GLB, en metros, con el rango entre lados y umbrales.

| Cota | 0043 | Por vuelo | Por cota |
|---|---|---|---|
| +0,5 | 0,31–0,38 | 0,04–0,11 | 0,13–0,20 |
| +1,0 | 0,51 | 0,44 | 0,10 |
| +1,5 | 0,59–0,66 | −0,10 a −0,03 | −0,22 a −0,16 |
| +2,0 | 0,88–0,94 | −0,10 a −0,04 | −0,19 a −0,13 |
| +2,5 | 0,63–0,68 | −0,02 a +0,03 | −0,02 a +0,03 |
| +3,0 | 0,52–0,58 | −0,03 a +0,03 | −0,13 a −0,07 |
| +3,5 | 0,64–0,73 | −0,03 a +0,06 | 0,00 a +0,08 |
| +4,0 | 0,51–0,59 | −0,11 a −0,02 | 0,13–0,21 |
| +4,5 | 0,39–0,52 | −0,07 a +0,06 | 0,39–0,52 |

Encuentros y vértices:

| | Por vuelo | Por cota |
|---|---|---|
| Vértices movidos que quedan bajo z = 0 | 170 565 de 859 986, hasta −0,66 m | 0 |
| Vértices compartidos con mallas fijas que se separan más de 1 mm | 0 de 709 | 0 de 709 |
| Bajada máxima | 1,15 m | 1,14 m |

En la variante por vuelo, los vértices que pasan bajo el arranque están a 0,36–0,76 m del muro. Antes estaban entre +0,09 y +0,93 m. Es el apilado de hiladas y cupulines junto al muro, que la sección no muestra a ese vuelo.

En la variante por cota no mejora +4,5 m. La sección se cierra hacia el eje (r ≈ 0,1 m) y las últimas hiladas del GLB siguen a r ≈ 0,5 m. Cambiar solo alturas no las acerca.

**Vista oblicua.** Se superpusieron el GLB 0043 y la copia por cota a las dos fotos registradas en 0041 (trip82 y Bruchez), con `superponer_camaras_fotos.py`. Lo que sigue es un juicio visual:
- **Mejora:** la fila de cupulines baja hasta quedar sobre los vanos, como en las fotos. En 0043 queda más alta.
- **Empeora:**
  - Los cupulines salen chatos. En las fotos son arcos altos.
  - Aparece una banda estirada a media altura. Allí el GLB tiene un escalón casi plano, sobre z ≈ 2,1, que g estira unas tres veces.
  - Hay más rendijas negras junto a los cupulines que en 0043. No se ha comprobado su origen.

No se capturó la visita web porque en este equipo no hay navegador sin ventana instalado. Láminas locales: [silueta por vuelo](../../renders/previas/0045/vuelo_seccion_por_vuelo.png) · [silueta por cota](../../renders/previas/0045/vuelo_seccion_por_cota.png) · [trip82](../../renders/previas/0045/trip82_foto_0043_cota.jpg) · [Bruchez](../../renders/previas/0045/bruchez_foto_0043_cota.jpg) (foto, 0043, por cota).

## Conclusión

Desde +1,5 m, bajar la cúpula según el vuelo ajusta la silueta a ±0,1 m. En el arranque y los cupulines, ninguna de las dos variantes globales sirve:
- **Por vuelo:** hunde el apilado bajo en el arranque.
- **Por cota:** respeta el apilado, pero aplasta los cupulines y no corrige la clave.

La diferencia allí no es solo de altura. Hay material junto al muro que la sección no tiene. Queda pendiente el ajuste local del arranque (opción 2) antes de decidir una corrección del cuerpo.

## Reproducción

```bash
.venv/bin/python scripts/ajustar_altura_por_vuelo.py                # GLB c113a88f…
.venv/bin/python scripts/ajustar_altura_por_vuelo.py --modo cota    # GLB b8cae041…
~/.local/opt/blender/blender -b --python-exit-code 1 -P scripts/silueta_glb_seccion.py -- --glb build/ensayo_altura_cota/modelos/dos-hermanas.glb.gz --hasta 5.6 --salida build/ensayo_altura_cota/vuelo_modelo_silueta_cota.json --sufijo _ensayo_cota
.venv/bin/python scripts/medir_vuelo_seccion.py --hasta 5.6 --vuelo-max 4.0 --modelo build/ensayo_altura_cota/vuelo_modelo_silueta_cota.json --salida build/ensayo_altura_cota/vuelo_seccion_cota.json --previa build/ensayo_altura_cota/vuelo_seccion_cota.png
~/.local/opt/blender/blender -b --python-exit-code 1 -P scripts/superponer_camaras_fotos.py -- --glb build/ensayo_altura_cota/modelos/dos-hermanas.glb.gz --sufijo _ensayo_cota
```

Para la variante por vuelo, lo mismo con `build/ensayo_altura/`. `silueta_glb_seccion.py` y `superponer_camaras_fotos.py` escriben sus láminas en `renders/previas/0043/` y `0041_*`. Las de este ensayo se movieron a `build/`. Los SHA-256 completos de entrada, salida y script están en los dos informes.

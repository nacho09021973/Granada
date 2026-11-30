# 0047 — Perfil del GLB llevado a la sección en perpendicular, en las ocho caras

30 de noviembre de 2026. 0045 y 0046 mostraron que el desajuste con la sección es el mismo en todo el perfil. Abajo el campo está demasiado cerca del muro; arriba está demasiado alto. Ni una corrección solo vertical ni una solo horizontal y local lo resuelven. Se ensaya llevar cada punto del perfil del GLB al punto más cercano del de la sección, en las ocho caras y sobre una copia. Esta decisión registra el ensayo. Su paso a la visita va aparte.

[Script](../../scripts/ensayar_perfil_normal.py) · [Informe](../../datos/ensayo_perfil_normal.json)

## Método

En el plano (vuelo, cota), Cm es la silueta lateral del GLB 0043 y Cs la de la sección, ambas de 0044. Se hacen monótonas, se promedian lados y umbrales y se remuestrean por longitud de arco.

- **Desplazamiento en el perfil.** A cada punto de Cm se le asigna el punto más cercano de Cs. El desplazamiento D = Cs − Cm va en la normal de Cs. Se suaviza a lo largo de Cm con σ = 0,15 m.
- **Desplazamiento de cada vértice.** Se calcula su vuelo respecto a la cara más cercana del octógono y su cota. Toma la media de D en los 24 puntos de Cm más cercanos, con pesos gaussianos de σ = 0,08 m.
- **Componente horizontal.** Se aplica en dirección radial, con magnitud Dv / cos(θ − θ_cara). Así el vuelo cambia exactamente Dv y la dirección es continua en las esquinas.
- **Componente vertical.** Se aplica tal cual.
- **Base.** Por debajo de 0,21 m no se mueve nada, y el desplazamiento llega a pleno a 0,35 m. La hilada 01 comparte vértices con los apoyos fijos hasta 0,203 m.
- **Centro.** A menos de 0,52 m del eje, que es donde termina Cm, el componente horizontal se reduce linealmente hasta 0 en el eje. La sección termina en el borde de la lámina (+4,529 m), así que la clave no está medida [UNVERIFIED].
- **Mallas.** Se mueven las mismas que en 0045: campo, cupulines, cierres, y frentes y adarajas del cupulín 00.

En el perfil, D va de 0,07 a 0,47 m hacia el eje y de 0,05 a 0,36 m hacia abajo. En 0045 la bajada llegaba a 1,15 m.

## Resultados

Silueta de la copia frente a la sección (sección menos GLB, en m), con los mismos scripts que en 0044.

| Cota | 0043 | 0045 por vuelo | 0046 paño 00 | 0047 |
|---|---|---|---|---|
| +0,5 | 0,31–0,38 | 0,04–0,11 | −0,03 a +0,04 | 0,02–0,09 |
| +1,0 | 0,51 | 0,44 | 0,12 | 0,11–0,12 |
| +1,5 | 0,59–0,66 | −0,10 a −0,03 | 0,19–0,25 | −0,01 a +0,05 |
| +2,0 | 0,88–0,94 | −0,10 a −0,04 | 0,86–0,92 | −0,03 a +0,04 |
| +2,5 | 0,63–0,68 | −0,02 a +0,03 | igual que 0043 | 0,03–0,08 |
| +3,0 | 0,52–0,58 | −0,03 a +0,03 | igual que 0043 | 0,01–0,07 |
| +3,5 | 0,64–0,73 | −0,03 a +0,06 | igual que 0043 | 0,00–0,09 |
| +4,0 | 0,51–0,59 | −0,11 a −0,02 | igual que 0043 | −0,07 a +0,01 |
| +4,5 | 0,39–0,52 | −0,07 a +0,06 | igual que 0043 | 0,03–0,16 |

- **Arranque:** ningún vértice movido queda por debajo de z = 0.
- **Uniones con lo fijo:** de los 709 vértices compartidos, ninguno se separa más de 1 mm.
- **Movimiento máximo:** 0,51 m hacia el eje y 0,36 m hacia abajo.
- **Planta, segunda vía.** Como boca de cada cupulín se toman sus vértices más bajos, en una banda de 5 cm. El radio medio de esa boca pasa de 3,311 m (rango 3,305–3,360) a 3,196 m (3,162–3,206). En la ortofoto, los cupulines están a 3,187 m (`datos/cupulines.json`). El ensayo no usa la planta, y aun así la planta se acerca a la ortofoto. Tomar los vértices más bajos como boca es una aproximación.

**En las fotos** (trip82 y Bruchez, `superponer_camaras_fotos.py`; juicio visual):
- **Mejora:**
  - No hay pliegue y el campo se ve continuo.
  - Los cupulines bajan hacia los vanos y salen más altos y arqueados, más parecidos a las fotos.
  - Sobre la cornisa aparece una repisa, como en la sección.
- **Queda igual:** las rendijas negras de los cupulines laterales, que ya estaban en 0043.
- **Nuevo:** una línea fina en el borde de la repisa.
- **Sin comprobar:** la vista desde la sala (no hay navegador sin ventana en este equipo) y la clave.

Láminas locales: [silueta](../../renders/previas/0047/vuelo_seccion_perfil.png) · [trip82](../../renders/previas/0047/trip82_foto_0043_ensayo.jpg) · [Bruchez](../../renders/previas/0047/bruchez_foto_0043_ensayo.jpg) (de arriba abajo: foto, 0043, ensayo y superposición).

## Límites

- **Interpretación de la sección:** se toma como la envolvente de toda la cara. Sigue abierta la contradicción del remate de 0043.
- **Clave:** queda fuera de la sección.
- **Simetría:** la corrección es igual en los 16 sectores. La sección solo mide dos caras.
- **Piezas:** las hiladas conservan su topología y su orden, pero no su forma exacta. Se cizallan y se estrechan hacia el eje.

## Reproducción

```bash
.venv/bin/python scripts/ensayar_perfil_normal.py          # GLB e0eefe27…
~/.local/opt/blender/blender -b --python-exit-code 1 -P scripts/silueta_glb_seccion.py -- --glb build/ensayo_perfil/modelos/dos-hermanas.glb.gz --hasta 5.6 --salida build/ensayo_perfil/vuelo_modelo_silueta_perfil.json --sufijo _ensayo_perfil
.venv/bin/python scripts/medir_vuelo_seccion.py --hasta 5.6 --vuelo-max 4.0 --modelo build/ensayo_perfil/vuelo_modelo_silueta_perfil.json --salida build/ensayo_perfil/vuelo_seccion_perfil.json --previa build/ensayo_perfil/vuelo_seccion_perfil.png
~/.local/opt/blender/blender -b --python-exit-code 1 -P scripts/superponer_camaras_fotos.py -- --glb build/ensayo_perfil/modelos/dos-hermanas.glb.gz --sufijo _ensayo_perfil
```

La entrada es el GLB de la visita 0043 (`13dc0cdc…`, en `web/modelos/` del commit 05fb672).

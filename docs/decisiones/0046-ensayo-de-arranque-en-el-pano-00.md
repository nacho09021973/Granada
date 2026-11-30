# 0046 — Ensayo de arranque en el paño 00: qué forma la silueta y empuje horizontal local

30 de noviembre de 2026. Opción 2 tras 0045: ajustar el arranque solo en el paño 00, que es donde están modelados los vanos. Se hizo en una copia del GLB. **La visita sigue en 0043.** El ensayo no se aplica.

[Diagnóstico](../../scripts/diagnosticar_silueta_arranque.py) · [Silueta por mallas, GLB 0043](../../datos/silueta_arranque_0043.json) · [Ensayo](../../scripts/ensayar_arranque_pano00.py) · [Informe](../../datos/ensayo_arranque_pano00.json)

## Qué forma la silueta baja

`diagnosticar_silueta_arranque.py` corta el GLB cota a cota con el mismo recorte que `silueta_glb_seccion.py` (y > 0, x < apotema + 3 mm). En cada cota anota la malla más cercana al muro. Coincide con la silueta renderizada de 0044 a menos de 1 cm en +0,5, +0,7, +0,9 y +1,3 m.

| Cota | Vuelo GLB | Lo forma | Vuelo sección |
|---|---|---|---|
| +0,10 | 0,00 | marco del vano (adaraja_00_1) | 0,53–0,58 |
| +0,30 | 0,36 | hilada 02 | 0,64–0,69 |
| +0,50 | 0,44 | hilada 04 | 0,76–0,82 |
| +0,70 | 0,43 | cupulín 00 | 0,89–0,94 |
| +0,90 | 0,55 | hilada 08 | 1,01–1,06 |
| +1,30 | 0,69 | hilada 12 | 1,23–1,30 |

- **Qué la forma:** los anillos del campo (hiladas 01 a 15), que dan la vuelta entera, y los cupulines 00 y 01. No es un defecto propio del paño 00. La sección muestra lo mismo en sus dos caras laterales.
- **Corte fino:** en un corte de 2 cm por el centro del paño (`--franja 0.02`), el perfil del GLB es casi el mismo, salvo el cupulín, que no está en el eje.
- **Sección:** tiene una repisa a +0,07 m de 0,53–0,58 m de fondo. El campo empieza ahí y sube unos 0,06 m de vuelo por cada 0,1 m de altura.
- **GLB:** las hiladas 01 a 05 ocupan ese hueco y suben unos 0,035 m de vuelo por cada 0,1 m de altura.
- **Cupulines en planta:** se midieron sobre la ortofoto con centro a 3,19 m del eje y 0,55 m de diámetro (`datos/cupulines.json`). Su borde exterior queda a unos 0,47–0,50 m del muro, cerca del final de la repisa. Es una cuenta aproximada.
- **Contradicción abierta (0043):** si la silueta de la sección es la envolvente de toda la cara, el remate de los vanos, a +0,186 m en el plano del muro, debería verse. No se ve.

## Ensayo: empuje horizontal en el sector del paño 00

x' = x − δ(z)·s(z)·w(θ), aplicado a las mismas mallas que 0045.
- **δ(z):** vuelo de la sección menos vuelo del GLB a la misma cota.
- **s(z):** 0 por debajo de 0,21 m; sube hasta 0,35 m y vuelve a 0 entre 1,2 y 2,0 m.
- **w(θ):** 1 en toda la cara (±22,5°) y 0 en el centro de las caras vecinas (±45°).

Los límites son elegidos, no medidos. Con w = 1 solo hasta ±11,25°, la silueta apenas mejoraba (0,11–0,18 m a +0,5 m). Las hiladas corren paralelas al muro hasta la esquina, y la envolvente la daban las partes próximas a la esquina, poco empujadas.

| Cota | 0043 | Ensayo |
|---|---|---|
| +0,5 | 0,31–0,38 | −0,03 a +0,04 |
| +1,0 | 0,51 | 0,12 |
| +1,5 | 0,59–0,66 | 0,19–0,25 |
| +2,0 a +4,5 | 0,39–0,94 | sin cambio |

Sección menos GLB, en metros.

- **Empuje:** máximo de 0,57 m; se mueven 37 mallas.
- **Uniones con lo fijo:** los 188 vértices compartidos con piezas fijas siguen juntos.
- **Lo que marca la silueta:** entre +0,6 y +1,5 m, los cupulines 00 y 01. El 01 está a 33° y solo se mueve a medias.

**En las fotos** (trip82 y Bruchez; juicio visual):
- **Mejora:** el arranque del paño 00 se separa del muro.
- **Empeora:**
  - Entre 1,2 y 2,0 m, donde el empuje se anula, el campo vuelve hacia el muro y forma un pliegue oscuro. A +2,0 m hay material unos 0,16 m más cerca del muro que a +1,5 m.
  - Aparecen grietas verticales junto a los cupulines del sector.
  - El paño 00 queda distinto de los vecinos.

Láminas locales: [silueta](../../renders/previas/0046/vuelo_seccion_arranque.png) · [trip82](../../renders/previas/0046/trip82_foto_0043_ensayo.jpg) · [Bruchez](../../renders/previas/0046/bruchez_foto_0043_ensayo.jpg) (de arriba abajo: foto, 0043, ensayo y superposición).

## Conclusión

Una corrección local del arranque no tiene dónde empalmar. La diferencia con la sección sigue entre 0,4 y 0,9 m hasta +4,5 m.

Con 0045:
- abajo el desajuste es horizontal;
- arriba basta bajar en vertical;
- es el mismo desajuste del perfil.

Siguiente ensayo, autorizado: llevar cada punto del perfil del GLB al punto correspondiente de la sección, moviéndolo en perpendicular al perfil, en las ocho caras.

## Reproducción

```bash
.venv/bin/python scripts/diagnosticar_silueta_arranque.py --salida datos/silueta_arranque_0043.json
.venv/bin/python scripts/ensayar_arranque_pano00.py          # GLB 3852fd3f…
~/.local/opt/blender/blender -b --python-exit-code 1 -P scripts/silueta_glb_seccion.py -- --glb build/ensayo_arranque/modelos/dos-hermanas.glb.gz --hasta 5.6 --salida build/ensayo_arranque/vuelo_modelo_silueta_arranque.json --sufijo _ensayo_arranque
.venv/bin/python scripts/medir_vuelo_seccion.py --hasta 5.6 --vuelo-max 4.0 --modelo build/ensayo_arranque/vuelo_modelo_silueta_arranque.json --salida build/ensayo_arranque/vuelo_seccion_arranque.json --previa build/ensayo_arranque/vuelo_seccion_arranque.png
~/.local/opt/blender/blender -b --python-exit-code 1 -P scripts/superponer_camaras_fotos.py -- --glb build/ensayo_arranque/modelos/dos-hermanas.glb.gz --sufijo _ensayo_arranque
```

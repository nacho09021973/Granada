# 0050 — La clave conserva su planta; contraste de la planta tras 0047

30 de noviembre de 2026. La comprobación en el navegador de la visita 0049 mostró que la clave central había encogido. La corrección de 0047 la empujaba hacia el eje porque la silueta de la sección se cierra hasta r ≈ 0,1 m a +4,5 m. El radio de la clave (`cupulilla_25`) bajó de 0,545 a 0,220 m, y el de las hiladas 41 a 45, de 0,54–0,69 a 0,21–0,39 m. La sección no llega a la clave. En cambio, en la zona central la planta de 0043 coincidía con la ortofoto (0044), que es mejor fuente en planta. El usuario pide arreglarlo antes del piloto de piezas. **GLB de la visita: `f4e7fd52…` (0049) → `6a58f546…` en geometría y, tras recalcular la luz (0049), el publicado.**

[Script](../../scripts/ensayar_perfil_normal.py) · [Informe](../../datos/ensayo_perfil_normal_0050.json) · Planta: [0043](../../datos/contraste_planta_glb_0043.json), [0047](../../datos/contraste_planta_glb_0047.json), [0050](../../datos/contraste_planta_glb_0050.json)

## Cambio

En `ensayar_perfil_normal.py`, el componente horizontal es 0 para r ≤ 0,9 m y sube con smoothstep hasta pleno en 1,3 m. El componente vertical no cambia. `--sin-planta-centro` reproduce 0047 bit a bit (GLB `e0eefe27…`).

Se corrigió también un fallo: `--entrada` no se resolvía como ruta absoluta. La orden de reproducción de 0048 con `--entrada build/0043/…` escribía el GLB, pero fallaba al escribir el informe.

La clave vuelve a 0,545 m de radio y baja de +4,67 a +4,53 m. Las hiladas 41 a 45 conservan su radio.

## Planta frente a la ortofoto

Se usa la medida de 0044 (`planta_glb.py` y `contrastar_planta_glb.py`, que ahora acepta `--glb`), con rayos cada 1 cm. Para el GLB 0043 el resultado es idéntico al archivo de 0044. Se da el valor en la posición registrada y, entre corchetes, el rango de los ocho controles (giros y desplazamientos). Un asterisco indica que la posición registrada supera a todos los controles.

| | Centro σ 1 cm | Centro σ 2 cm | Cuerpo σ 1 cm | Exterior σ 1 cm |
|---|---|---|---|---|
| 0043 | 13,62 [12,37–13,76] | 7,37 [6,47–7,32] * | 10,70 [10,47–11,37] | 8,21 [7,69–8,32] |
| 0047 | 12,33 [11,68–13,39] | 5,93 [5,85–6,66] | 10,54 [10,34–10,95] | 7,71 [7,67–7,99] |
| 0050 | 13,62 [12,39–13,52] * | 7,06 [6,42–7,09] | 10,54 [10,35–10,95] | 7,71 [7,67–7,99] |

- **Centro:** 0047 lo estropeaba y 0050 lo recupera.
- **Exterior:** 0047 empeora el acuerdo con la ortofoto y 0050 no lo cambia. El valor registrado queda en el extremo bajo de los controles.
- **Cupulines.** El centro de la superficie visible desde abajo, con la medida de 0044, queda en 3,287 m en 0043 y en 3,005 m en 0047 y 0050. La ortofoto da 3,187 m, así que el error pasa de +0,10 a −0,18 m. Los 16 cupulines siguen siendo más oscuros que los controles girados (mediana 83 frente a unos 150–170).

**Corrección de 0047.** Allí se dijo que la boca de los cupulines «se acerca a la ortofoto» (de 3,31 a 3,20 m), tomando como boca los vértices más bajos. Con la medida establecida en 0044 ocurre lo contrario. Aquella aproximación no era robusta. El empuje horizontal del arranque es mayor de lo que admite la ortofoto. Queda abierto.

## Silueta frente a la sección

Sección menos GLB, en metros.

| Cota | 0047 | 0050 |
|---|---|---|
| +0,5 a +3,0 | igual | igual (de −0,03 a +0,12) |
| +3,5 | 0,00–0,09 | 0,07–0,16 |
| +4,0 | −0,07 a +0,01 | 0,23–0,32 |
| +4,5 | 0,03–0,16 | 0,36–0,49 |

Arriba se vuelve casi a 0043. Es el precio de conservar la planta del centro: la ortofoto y la silueta lateral no casan en la corona. Puede deberse a la elección del corte o a que la sección no sea una envolvente (0043).

[Silueta](../../datos/vuelo_seccion_cupula_0050.json)

## Comprobaciones

| Comprobación | Resultado |
|---|---|
| Boca del cupulín 00 (`--seguir-cupulin`), sala / oblicua | 1191 / 1218; en 0043, 984 / 984 |
| Sin cubierta, rejillas de 64 / 128 | 111 / 377; en 0043, 148 / 622 |
| Luz en los vanos | sin cambio |
| Encaje del paño 00 (`--exigir`) | pasa |
| Luz recalculada (`reiluminar_visita.py`) | el GLB instalado coincide con un recálculo en 2999 de 3000 vértices ([control](../../datos/control_reiluminar_0050.json)) |
| Tests | pasan 798; se salta 1 (el de 0044) |
| Navegador (`comprobar_visita_web.cjs`, local) | pasa; la roseta de la clave vuelve a verse desde la sala |

Informes: [visita](../../datos/comprobacion_visita_0050.json) · [encaje](../../datos/comprobacion_encaje_0050.json). Para el navegador se instalaron `puppeteer-core` y `@sparticuz/chromium` en `build/comprobacion-web/`. Láminas locales en `renders/previas/0050_web/` y `renders/previas/0050/`.

## Reproducción

```bash
G=build/0043/modelos/dos-hermanas.glb.gz   # git show 05fb672:web/modelos/dos-hermanas.{glb.gz,json}
.venv/bin/python scripts/ensayar_perfil_normal.py --entrada $G --salida build/0050/modelos --informe datos/ensayo_perfil_normal_0050.json
blender -b --python-exit-code 1 -P scripts/comprobar_alturas_visita.py -- --antes $G --despues build/0050/modelos/dos-hermanas.glb.gz --informe datos/comprobacion_visita_0050.json --vanos-cambiados --seguir-cupulin
blender -b --python-exit-code 1 -P scripts/comprobar_encaje_pano_glb.py -- --antes $G --despues build/0050/modelos/dos-hermanas.glb.gz --informe datos/comprobacion_encaje_0050.json --exigir
.venv/bin/python scripts/ensayar_perfil_normal.py --entrada $G --salida build/0050/modelos --informe datos/ensayo_perfil_normal_0050.json --verificacion datos/comprobacion_visita_0050.json --encaje datos/comprobacion_encaje_0050.json
blender -b --python-exit-code 1 -P scripts/reiluminar_visita.py -- --entrada build/0050/modelos/dos-hermanas.glb.gz --salida build/0050_luz/modelos
cp build/0050_luz/modelos/dos-hermanas.* web/modelos/
blender -b --python-exit-code 1 -P scripts/planta_glb.py -- --glb <GLB> --salida build/planta_<v>.npz
.venv/bin/python scripts/contrastar_planta_glb.py --glb <GLB> --planta build/planta_<v>.npz --salida datos/contraste_planta_glb_<v>.json --previa build/contraste_planta_<v>.png
```

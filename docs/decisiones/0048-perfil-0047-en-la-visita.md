# 0048 — La corrección de perfil de 0047 pasa a la visita

30 de noviembre de 2026. El usuario autoriza llevar a la visita el ensayo de 0047. Allí se lleva el perfil del GLB al de la sección moviendo cada punto en perpendicular al perfil, en las ocho caras. **El GLB de la visita pasa de `13dc0cdc…` (0043) a `e0eefe27…`.** No cambian la sala, el tambor, los vanos ni el paño 00 por debajo de 0,21 m.

## Comprobaciones de 0043 repetidas

**Encaje del paño 00** (`comprobar_encaje_pano_glb.py --exigir`, [informe](../../datos/comprobacion_encaje_0047.json)): 0 pares transversales. El error de las crestas es 9,7·10⁻⁹ m, igual que en 0043.

**Visibilidad y cobertura** (`comprobar_alturas_visita.py --vanos-cambiados --seguir-cupulin`, [informe](../../datos/comprobacion_visita_0047.json)):

| | 0043 | 0048 |
|---|---|---|
| Boca del cupulín 00, sala / oblicua (de 4225 rayos) | 984 / 984 | 1191 / 1218 |
| Sin cubierta, rejilla de 64 (3096 rayos) | 148 | 110 |
| Sin cubierta, rejilla de 128 (12 644 rayos) | 622 | 367 |
| Luz en los vanos del paño 00: sala / frontal / lateral | 15-13 / 155-266 / 192-39 | igual |
| Piezas del paño visibles | 16 y 17 | 16 y 17 |

**La prueba de la boca tuvo que cambiar.** Apunta al centro del piloto del cupulín 00, que es fijo. En el GLB nuevo el cupulín se desplaza de media 0,33 m hacia el eje y 0,21 m hacia abajo; la boca, unos 0,11 m. Con el centro fijo, la vista oblicua da 53 rayos y la prueba falla. Los rayos llegan a donde estaba el cupulín, no a donde está.

Se añadió la opción `--seguir-cupulin`, que desplaza el centro de la prueba lo mismo que la media de los vértices del cupulín 00. Con ella pasa, y se ven más rayos que en 0043. Las dos ejecuciones quedan descritas aquí; el informe guardado es el de `--seguir-cupulin`.

**Silueta de la visita** ([GLB](../../datos/vuelo_modelo_silueta_cupula_0047.json) · [comparación](../../datos/vuelo_seccion_cupula_0047.json)): es la misma que la del ensayo 0047. La diferencia con la sección es de 0,16 m o menos en todas las cotas, de +0,5 a +4,5 m.

**Tests:** pasan 798. Se salta el control de aristas de 0044 (`test_contraste_planta_seccion.py`), porque ese control solo se aplica mientras la visita contiene el GLB 0043.

**Sin comprobar:** la navegación en el navegador (`comprobar_visita_web.cjs`), porque en este equipo no hay navegador sin ventana. Queda pendiente para el equipo con Chrome o Playwright.

## Ficha

`web/modelos/dos-hermanas.json` tiene ahora:
- `ensayo_perfil`, con el script y el informe;
- `comprobacion_boca`, con `seguir_cupulin`;
- `verificacion_alturas` y `verificacion_encaje`, con el SHA-256 de cada informe.

La boca anterior queda en `controles_antes_del_ajuste`. `iluminacion_vertices` se conserva sin recalcular, como desde 0038.

## Pendiente

- **Clave:** no está medida. La sección termina en +4,529 m.
- **Remate:** sigue abierta la contradicción de 0043. Si la sección es la envolvente de la cara, el remate de los vanos debería verse.
- **Planta del cuerpo:** la retícula de la ortofoto no corresponde al despiece del modelo (0044–0045).
- **Línea en el borde de la repisa:** se ve en las fotos y no se ha estudiado.
- **Navegación web:** sin comprobar (ver arriba).

## Reproducción

La entrada es el GLB 0043, que ya no está en `web/modelos/`:

```bash
mkdir -p build/0043/modelos
git show 05fb672:web/modelos/dos-hermanas.glb.gz > build/0043/modelos/dos-hermanas.glb.gz
git show 05fb672:web/modelos/dos-hermanas.json > build/0043/modelos/dos-hermanas.json
G=build/0043/modelos/dos-hermanas.glb.gz
.venv/bin/python scripts/ensayar_perfil_normal.py --entrada $G --salida build/0047/modelos
~/.local/opt/blender/blender -b --python-exit-code 1 -P scripts/comprobar_alturas_visita.py -- --antes $G --despues build/0047/modelos/dos-hermanas.glb.gz --informe datos/comprobacion_visita_0047.json --vanos-cambiados --seguir-cupulin
~/.local/opt/blender/blender -b --python-exit-code 1 -P scripts/comprobar_encaje_pano_glb.py -- --antes $G --despues build/0047/modelos/dos-hermanas.glb.gz --informe datos/comprobacion_encaje_0047.json --exigir
.venv/bin/python scripts/ensayar_perfil_normal.py --entrada $G --salida build/0047/modelos --verificacion datos/comprobacion_visita_0047.json --encaje datos/comprobacion_encaje_0047.json
cp build/0047/modelos/dos-hermanas.* web/modelos/
~/.local/opt/blender/blender -b --python-exit-code 1 -P scripts/silueta_glb_seccion.py -- --hasta 5.6 --salida datos/vuelo_modelo_silueta_cupula_0047.json --sufijo _cupula_0047
.venv/bin/python scripts/medir_vuelo_seccion.py --hasta 5.6 --vuelo-max 4.0 --modelo datos/vuelo_modelo_silueta_cupula_0047.json --salida datos/vuelo_seccion_cupula_0047.json --previa renders/previas/0047/vuelo_seccion_cupula_0047.png
```

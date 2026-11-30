# 0049 — Luz de vértices recalculada sobre la geometría de la visita

30 de noviembre de 2026. Los colores de vértice del GLB de la visita (COLOR_0) son la luz de los vanos. Los calcula `luz_de_vanos` (`scripts/detalle_visita.py`) al exportar. Pero se calcularon sobre la geometría exportada antes de los ajustes que vinieron después: la rebaja de salientes de 0040 y el perfil de 0047–0048. La ficha lo decía: «conservada del control 0038; no recalculada tras el ajuste geométrico». En 0048 los vértices se movieron hasta 0,5 m, y las sombras guardadas ya no correspondían a la forma. El usuario eligió corregirlo (opción 1 de las mejoras de realismo). **GLB de la visita: `e0eefe27…` → `f4e7fd52…`, con la misma geometría.**

[Script](../../scripts/reiluminar_visita.py) · [Control 0043](../../datos/control_reiluminar_0043.json) · [Control 0048](../../datos/control_reiluminar_0048.json) · [Control 0049](../../datos/control_reiluminar_0049.json) · [Vista de la luz](../../scripts/vista_luz_vertices.py)

## Método

`reiluminar_visita.py` repite el cálculo del exportador sobre el GLB ya hecho y solo reescribe los accesores COLOR_0.
- **Rayos:** para cada vértice (543 285 puntos distintos), cuántos de los 16 focos de los vanos ve sin obstáculo. Los focos están a la apotema menos 0,10 m, a ±0,59 m del eje de cada cara y a z = −0,83 m. Todas las mallas cuentan como obstáculo.
- **Niveles:** las intensidades son los 17 niveles que escribe el exportador. Se leyeron del GLB 0043, donde hay exactamente 17 valores distintos. Salen del atributo de 8 bits en sRGB de Blender pasado a lineal. La fórmula 0,32 + 0,68·√(n/16) con la ida y vuelta sRGB da los mismos niveles salvo n = 11 y 12.
- **Geometría:** el script comprueba que no cambia.

## Controles

- **El cálculo reproduce al exportador** (GLB 0043, 3000 vértices al azar, semilla 0): coinciden 2930. Por grupos:

  | Grupo | Coinciden |
  |---|---|
  | hiladas | 1972 / 1980 |
  | adarajas | 227 / 227 |
  | sala | 452 / 452 |
  | tambor | 129 / 129 |
  | cupulines | 29 / 41 |
  | cierres (cupulillas) | 48 / 98 |

  Las diferencias están en las mallas que 0040 retocó después de calcular la luz.
- **Cuánto estaba desfasada la luz de 0048** ([control](../../datos/control_reiluminar_0048.json)): en el GLB 0048 coincidían 1983 de 3000 (percentil 95 de la diferencia: 0,30). Por grupos, 1072 de 1980 hiladas, 23 de 41 cupulines y 44 de 98 cierres. Adarajas, sala y tambor, que no se movieron, coincidían todos.
- **Cambio aplicado:** se modifican 1 163 378 vértices de GLB. La mediana del cambio es 0 y el percentil 95, 0,34 (en una escala de 0 a 1). Cambian más de 0,05 un total de 245 301 vértices.
- **GLB instalado:** coincide con un recálculo independiente en 2999 de 3000 vértices; la diferencia máxima es 0,03.
- **Geometría y ficha:** la geometría es idéntica, así que las comprobaciones de 0048 (boca, cobertura, vanos, encaje) siguen valiendo. La ficha guarda en `iluminacion_vertices` el método, el SHA-256 del script y el GLB de entrada. Pasan 798 tests y se salta 1, el control de 0044.

**Visual** (Workbench, solo con los colores de vértice; láminas locales en `renders/previas/0049/`):
- con la luz antigua se ve un anillo oscuro continuo alrededor de la cúpula y brillos blancos en el borde de los cupulines;
- con la luz recalculada desaparece el anillo, la repisa y las piezas tienen sombra propia, los pozos quedan oscuros y el centro gana relieve.

No se ha comprobado en el navegador.

## Pendiente

- `corregir_alturas_alzado.py` sigue escribiendo el texto fijo «conservada del control 0038». Si se vuelve a usar, hay que pasar después `reiluminar_visita.py`.
- El modelo de luz es el del exportador: visibilidad directa de 16 focos, sin rebotes ni color. La luz con rebotes calculada en Cycles es la opción 2 de las mejoras.

## Reproducción

```bash
blender -b --python-exit-code 1 -P scripts/reiluminar_visita.py -- --entrada build/0043/modelos/dos-hermanas.glb.gz --control 3000 --informe datos/control_reiluminar_0043.json
blender -b --python-exit-code 1 -P scripts/reiluminar_visita.py -- --entrada <GLB e0eefe27, ver 0048> --salida build/0049/modelos
blender -b --python-exit-code 1 -P scripts/reiluminar_visita.py -- --entrada build/0048/modelos/dos-hermanas.glb.gz --control 3000 --informe datos/control_reiluminar_0048.json
cp build/0049/modelos/dos-hermanas.* web/modelos/
blender -b --python-exit-code 1 -P scripts/reiluminar_visita.py -- --entrada web/modelos/dos-hermanas.glb.gz --control 3000 --informe datos/control_reiluminar_0049.json
blender -b --python-exit-code 1 -P scripts/vista_luz_vertices.py -- --glb web/modelos/dos-hermanas.glb.gz --salida renders/previas/0049/luz_sala_0049.png --vista sala
```

El GLB 0043 se obtiene con `git show 05fb672:web/modelos/dos-hermanas.glb.gz`. El GLB 0048, con `git show a4f2d63:web/modelos/dos-hermanas.glb.gz`.

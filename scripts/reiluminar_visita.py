"""Recalcula la luz de los vanos (COLOR_0) de un GLB de la visita sin tocar su geometría.

Mismo cálculo que `luz_de_vanos` de `scripts/detalle_visita.py`, que corre al
exportar: para cada vértice, cuántos de los dieciséis focos de los vanos
(apotema − 0,10 m, ±0,59 m del eje de cada cara, z = −0,83 m) ve sin
obstáculo, con todas las mallas como oclusoras. Intensidad
0,32 + 0,68·√(vistos/16), en gris, con los niveles exactos que escribe el exportador (NIVELES_U16). Los colores de un GLB corregido después
(0040, 0048) seguían siendo los de la geometría exportada antes del ajuste.

Solo reescribe los accesores COLOR_0 (uint16 normalizado, VEC4) del binario.

Uso (Blender, por mathutils.bvhtree):
  blender -b --python-exit-code 1 -P scripts/reiluminar_visita.py -- \
      --entrada web/modelos/dos-hermanas.glb.gz --salida build/reiluminado/modelos
  # control: compara con los colores guardados en N vértices al azar, sin escribir
  blender -b -P scripts/reiluminar_visita.py -- --entrada <GLB> --control 3000
"""
import argparse
import gzip
import hashlib
import json
import struct
import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
ALCANCE_FOCO = 0.10
DESPLAZAMIENTO_VANO = 0.59
Z_FOCO = -0.83


# Los 17 niveles (0–16 vanos vistos) tal como los escribe el exportador de Blender:
# atributo BYTE_COLOR (8 bits en sRGB) pasado a lineal y a uint16 en el glTF.
# Leídos del COLOR_0 del GLB de la visita 0043 (git show 05fb672), donde
# son exactamente 17 valores distintos. 0,32 + 0,68·√(n/16) por la ida y vuelta
# sRGB da los mismos salvo n = 11 y 12 (redondeo interno de Blender).
NIVELES_U16 = np.array([20876, 32179, 36591, 40449, 43147, 45947, 48359, 50341, 52369,
                        54445, 56032, 57646, 59287, 60955, 62650, 64372, 65535])


def intensidad_de(vistos):
    return NIVELES_U16[np.round(vistos).astype(int)] / 65535


def abrir(path):
    datos = gzip.decompress(path.read_bytes())
    n = struct.unpack_from("<I", datos, 12)[0]
    j = json.loads(datos[20:20 + n])
    binario = bytearray(datos[28 + n:])
    return datos, j, binario


def vista(j, binario, i):
    a = j["accessors"][i]
    v = j["bufferViews"][a["bufferView"]]
    tipo = {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]]
    columnas = {"VEC3": 3, "VEC4": 4, "SCALAR": 1}[a["type"]]
    tam = np.dtype(tipo).itemsize * columnas
    assert v.get("byteStride", tam) == tam
    offset = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    return offset, tipo, columnas, a["count"]


def leer_mallas(j, binario):
    """Vértices en coordenadas de Blender (x, −z_gltf, y_gltf) y triángulos, por primitiva."""
    prims = []
    for nodo in j["nodes"]:
        if "mesh" not in nodo:
            continue
        assert "children" not in nodo and "matrix" not in nodo
        assert nodo.get("rotation", [0, 0, 0, 1]) == [0, 0, 0, 1]
        escala = np.array(nodo.get("scale", [1, 1, 1]))
        traslado = np.array(nodo.get("translation", [0, 0, 0]))
        for p in j["meshes"][nodo["mesh"]]["primitives"]:
            o, t, c, n = vista(j, binario, p["attributes"]["POSITION"])
            v = np.frombuffer(binario, t, n * c, o).reshape(-1, c).astype(float) * escala + traslado
            o, t, c, n = vista(j, binario, p["indices"])
            f = np.frombuffer(binario, t, n * c, o).reshape(-1, 3).astype(np.int64)
            prims.append(dict(nodo=nodo["name"], v=v[:, [0, 2, 1]] * [1, -1, 1], f=f,
                              color=p["attributes"].get("COLOR_0")))
    return prims


def focos(apotema):
    return np.array([[(apotema - ALCANCE_FOCO) * cos(a) - s * sin(a),
                      (apotema - ALCANCE_FOCO) * sin(a) + s * cos(a), Z_FOCO]
                     for a in np.arange(8) * pi / 4 for s in (-DESPLAZAMIENTO_VANO, DESPLAZAMIENTO_VANO)])


def visibles(arbol, puntos, fs):
    cuenta = np.zeros(len(puntos))
    for foco in fs:
        delta = foco - puntos
        largo = np.linalg.norm(delta, axis=1)
        dirs = delta / np.maximum(largo[:, None], 1e-8)
        origen = puntos + 0.002 * dirs
        cuenta += np.fromiter((arbol.ray_cast(o, d, float(l) - 0.003)[0] is None
                               for o, d, l in zip(origen, dirs, largo)), dtype=bool, count=len(puntos))
    return cuenta


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--entrada", type=Path, default=ROOT / "web/modelos/dos-hermanas.glb.gz")
    ap.add_argument("--salida", type=Path)
    ap.add_argument("--control", type=int, help="solo compara N vértices al azar con los colores guardados")
    ap.add_argument("--informe", type=Path)
    a = ap.parse_args(argv)
    a.entrada = a.entrada.resolve()
    datos, j, binario = abrir(a.entrada)
    ficha = json.loads(a.entrada.with_name("dos-hermanas.json").read_text())
    apotema = ficha["sector_00"]["apotema_m"]
    prims = leer_mallas(j, binario)
    todos = np.vstack([p["v"] for p in prims])
    offsets = np.cumsum([0] + [len(p["v"]) for p in prims])
    tris = np.vstack([p["f"] + off for p, off in zip(prims, offsets[:-1])])
    arbol = BVHTree.FromPolygons(todos.tolist(), tris.tolist(), all_triangles=True)
    unicos, inversa = np.unique(np.round(todos, 6), axis=0, return_inverse=True)
    inversa = inversa.ravel()
    fs = focos(apotema)

    if a.control:
        rng = np.random.default_rng(0)
        elegidos = rng.choice(len(todos), a.control, replace=False)
        nuevo = intensidad_de(visibles(arbol, todos[elegidos], fs))
        guardado = np.empty(len(elegidos))
        for k, idx in enumerate(elegidos):
            ip = int(np.searchsorted(offsets, idx, side="right") - 1)
            o, t, c, n = vista(j, binario, prims[ip]["color"])
            col = np.frombuffer(binario, t, n * c, o).reshape(-1, c)
            guardado[k] = col[idx - offsets[ip], 0] / 65535
        dif = np.abs(nuevo - guardado)
        nodos = [prims[int(np.searchsorted(offsets, i, side="right") - 1)]["nodo"] for i in elegidos]
        resumen = dict(entrada=str(a.entrada.relative_to(ROOT)), muestras=a.control,
                       iguales_1e3=int((dif < 1e-3).sum()), dif_mediana=float(np.median(dif)),
                       dif_p95=float(np.percentile(dif, 95)), dif_max=float(dif.max()),
                       iguales_por_grupo={})
        for g in ("hilada", "cupulin", "cupulilla", "adaraja", "sala", "tambor"):
            m = np.array([n.startswith(g) for n in nodos])
            if m.any():
                resumen["iguales_por_grupo"][g] = [int((dif[m] < 1e-3).sum()), int(m.sum())]
        print(json.dumps(resumen), flush=True)
        if a.informe:
            a.informe.write_text(json.dumps(resumen, indent=1) + "\n")
        return

    print(f"Visibilidad de {len(unicos)} puntos a 16 vanos…", flush=True)
    vistos = visibles(arbol, unicos, fs)
    intensidad = intensidad_de(vistos)[inversa]
    antes = []
    for p, off in zip(prims, offsets[:-1]):
        o, t, c, n = vista(j, binario, p["color"])
        assert t == "<u2" and c == 4
        viejo = np.frombuffer(binario, t, n * c, o).reshape(-1, 4)
        antes.append(viejo[:, 0] / 65535)
        rgba = np.full((n, 4), 65535, dtype="<u2")
        rgba[:, :3] = np.round(intensidad[off:off + n, None] * 65535).astype("<u2")  # exacto: viene de NIVELES_U16
        binario[o:o + rgba.nbytes] = rgba.tobytes()
    antes = np.concatenate(antes)
    texto = json.dumps(j, separators=(",", ":")).encode()
    texto += b" " * ((-len(texto)) % 4)
    glb = struct.pack("<III", 0x46546C67, 2, 28 + len(texto) + len(binario))
    glb += struct.pack("<I4s", len(texto), b"JSON") + texto + struct.pack("<I4s", len(binario), b"BIN\0") + bytes(binario)
    sha_geom_antes = hashlib.sha256(b"".join(p["v"].tobytes() for p in prims)).hexdigest()
    a.salida.mkdir(parents=True, exist_ok=True)
    archivo = a.salida / "dos-hermanas.glb.gz"
    archivo.write_bytes(gzip.compress(glb, mtime=0))
    _, j2, b2 = abrir(archivo)
    assert hashlib.sha256(b"".join(p["v"].tobytes() for p in leer_mallas(j2, b2))).hexdigest() == sha_geom_antes
    cambio = np.abs(intensidad - antes)
    ficha.update(sha256_glb=hashlib.sha256(glb).hexdigest(), bytes_gzip=archivo.stat().st_size,
                 puntos_visibilidad=int(len(unicos)),
                 iluminacion_vertices=dict(
                     metodo="luz_de_vanos recalculada sobre esta geometría (scripts/reiluminar_visita.py)",
                     sha256_script=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                     sha256_glb_entrada=hashlib.sha256(datos).hexdigest(),
                     vertices=int(len(intensidad)), cambio_mediano=round(float(np.median(cambio)), 4),
                     cambio_p95=round(float(np.percentile(cambio, 95)), 4),
                     cambio_max=round(float(cambio.max()), 4),
                     vertices_cambio_mayor_0_05=int((cambio > 0.05).sum())))
    (a.salida / "dos-hermanas.json").write_text(json.dumps(ficha, indent=2) + "\n")
    print(json.dumps(ficha["iluminacion_vertices"]), flush=True)


if __name__ == "__main__":
    main()

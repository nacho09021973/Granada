"""Proyecta el intradós del GLB de la visita por primeros impactos desde abajo.

Ejecutar con Blender. El NPZ guarda el nombre de la malla en cada impacto,
su cota y la escala del muestreo. Las filas crecen hacia -Y como en el
registro de la talla del paño 00.
"""

import argparse
import gzip
import hashlib
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--glb", type=Path, default=ROOT / "web/modelos/dos-hermanas.glb.gz"
    )
    ap.add_argument(
        "--paso", type=float, default=0.01, help="distancia entre rayos (m)"
    )
    ap.add_argument(
        "--salida", type=Path, default=ROOT / "renders/previas/0044/planta_glb.npz"
    )
    args = ap.parse_args(
        sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    )
    if not np.isfinite(args.paso) or args.paso <= 0:
        ap.error("el paso debe ser positivo y finito")
    bruto = gzip.decompress(args.glb.read_bytes())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with tempfile.TemporaryDirectory() as carpeta:
        archivo = Path(carpeta) / "planta.glb"
        archivo.write_bytes(bruto)
        bpy.ops.import_scene.gltf(filepath=str(archivo))
    escena = bpy.context.scene
    grafo = bpy.context.evaluated_depsgraph_get()
    nombres = sorted(o.name for o in escena.objects if o.type == "MESH")
    indice = {nombre: i for i, nombre in enumerate(nombres)}
    n = int(np.ceil(3.60 / args.paso))
    eje = np.arange(-n, n + 1) * args.paso
    grupos = np.full((len(eje), len(eje)), -1, dtype=np.int16)
    cotas = np.full(grupos.shape, np.nan, dtype=np.float32)
    for i, y in enumerate(-eje):
        for j, x in enumerate(eje):
            if x * x + y * y > 3.60**2:
                continue
            hit, punto, _, _, objeto, _ = escena.ray_cast(
                grafo, (x, y, -2), (0, 0, 1), distance=9
            )
            if hit:
                grupos[i, j] = indice[objeto.name]
                cotas[i, j] = punto.z
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        args.salida,
        eje_m=eje,
        grupos=grupos,
        z_m=cotas,
        nombres=nombres,
        sha256_glb=hashlib.sha256(bruto).hexdigest(),
    )
    print(args.salida, grupos.shape, flush=True)


if __name__ == "__main__":
    main()

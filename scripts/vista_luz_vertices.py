"""Render Workbench de un GLB de la visita mostrando solo su luz de vértices (COLOR_0).

Para comparar la luz guardada en el GLB sin navegador: luz plana, color del
atributo de vértice, cámara desde la sala como el inicio de `web/visita.js`
(origen a suelo + 1,6 m, mirando a la clave) o vista oblicua hacia el paño 00.

Uso: blender -b --python-exit-code 1 -P scripts/vista_luz_vertices.py -- --glb RUTA --salida PNG [--vista sala|pano]
"""
import argparse
import gzip
import json
import sys
import tempfile
from pathlib import Path

import bpy
from mathutils import Vector


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--glb", type=Path, required=True)
    ap.add_argument("--salida", type=Path, required=True)
    ap.add_argument("--vista", choices=("sala", "pano"), default="sala")
    ap.add_argument("--lado", type=int, default=900)
    a = ap.parse_args(argv)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with tempfile.TemporaryDirectory() as t:
        glb = Path(t) / "m.glb"
        glb.write_bytes(gzip.decompress(a.glb.read_bytes()))
        bpy.ops.import_scene.gltf(filepath=str(glb))
    ficha = json.loads(a.glb.with_name("dos-hermanas.json").read_text())
    suelo = ficha["suelo_m"]
    escena = bpy.context.scene
    escena.render.engine = "BLENDER_WORKBENCH"
    escena.display.shading.light = "FLAT"
    escena.display.shading.color_type = "VERTEX"
    escena.render.resolution_x = escena.render.resolution_y = a.lado
    escena.view_settings.view_transform = "Standard"
    if a.vista == "sala":
        origen, objetivo, lente = Vector((0, -0.8, suelo + 1.6)), Vector((0, 0, 3.0)), 12
    else:
        apo = ficha["sector_00"]["apotema_m"]
        origen, objetivo, lente = Vector((-1.2, -1.0, suelo + 2.2)), Vector((apo - 0.4, 0, 0.6)), 18
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = lente
    cam.data.clip_start = 0.01
    escena.collection.objects.link(cam)
    cam.location = origen
    cam.rotation_euler = (objetivo - origen).to_track_quat("-Z", "Y").to_euler()
    escena.camera = cam
    escena.render.filepath = str(a.salida.resolve())
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()

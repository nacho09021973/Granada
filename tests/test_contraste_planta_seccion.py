"""Controles de 0044 sobre los límites del raster y la proyección del GLB."""

import gzip
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from alzado_ferrer_cupulines import leer  # noqa: E402
from contrastar_planta_glb import juntas, pixeles  # noqa: E402
from medir_vuelo_seccion import vuelo_en_filas  # noqa: E402


def test_las_filas_fuera_de_la_foto_carecen_de_medida():
    borde = np.array([40, 32, 21])
    filas = np.array([-3, -1, 0, 1, 2, 3])
    esperado = [np.nan, np.nan, 0.4, 0.24, 0.02, np.nan]
    np.testing.assert_allclose(vuelo_en_filas(borde, filas, 20, 1, 50), esperado)


def test_se_proyecta_el_encuentro_sin_contar_el_fondo():
    eje = np.array([-1, 0, 1])
    grupos = np.array([[1, 2, 0], [1, 1, 0], [0, 0, 0]])
    xy = juntas(eje, grupos)
    np.testing.assert_allclose(xy, [[-0.5, 1], [0, 0.5]])
    uv = pixeles(xy, (2048, 2035))
    assert uv[0, 0] < uv[1, 0] == 2048
    assert uv[0, 1] < uv[1, 1] < 2035


def test_diferencia_a_dos_metros_con_pixeles_y_aristas_del_glb():
    """Contraste sin el render lateral ni los perfiles interpolados."""
    archivo = ROOT / "web/modelos/dos-hermanas.glb.gz"
    informe = json.loads((ROOT / "datos/vuelo_seccion_cupula.json").read_text())
    modelo = informe["modelos"][0]
    if (
        hashlib.sha256(gzip.decompress(archivo.read_bytes())).hexdigest()
        != modelo["sha256_glb"]
    ):
        pytest.skip("La visita ya no contiene el GLB del contraste")
    fuente = ROOT / informe["imagen"]
    if not fuente.exists():
        pytest.skip("Falta la sección local de Almagro")
    assert hashlib.sha256(fuente.read_bytes()).hexdigest() == informe["sha256_imagen"]

    # A z=2, cualquier extremo del corte horizontal está en una arista.
    # La hemicúpula recortada contiene los puntos admitidos y está contenida
    # en la cúpula completa. Acotamos así su x máxima sin repetir el render.
    z = 2.0
    max_todo, max_admitido = -np.inf, -np.inf
    muro = informe["apotema_modelo_m"]
    for v, f in leer(archivo).values():
        if not v[:, 2].min() < z < v[:, 2].max():
            continue
        tri = v[f]
        for i in range(3):
            a, b = tri[:, i], tri[:, (i + 1) % 3]
            cruza = (a[:, 2] < z) != (b[:, 2] < z)
            if not np.any(cruza):
                continue
            a, b = a[cruza], b[cruza]
            xy = (
                a[:, :2]
                + ((z - a[:, 2]) / (b[:, 2] - a[:, 2]))[:, None] * (b - a)[:, :2]
            )
            max_todo = max(max_todo, xy[:, 0].max())
            dentro = (xy[:, 1] >= 0.0005) & (xy[:, 0] <= muro + 0.003)
            if np.any(dentro):
                max_admitido = max(max_admitido, xy[dentro, 0].max())
    assert 0 <= max_todo - max_admitido < 0.005

    gris = np.asarray(Image.open(fuente).convert("L"))
    escala = informe["px_por_m"]
    origen = informe["fila_arranque"]
    alzado = json.loads((ROOT / "datos/alzado_sala.json").read_text())["niveles"]
    banda = gris[int(origen + 0.25 * escala) : alzado["pie_ventanas_tambor"]["fila_px"]]
    fila = gris[round(origen - z * escala)]
    vuelos = []
    for u in (240, 245, 250):
        for r, m in ((fila, banda), (fila[::-1], banda[:, ::-1])):
            vuelos.append(
                (np.argmax(r < u) - np.median(np.argmax(m < u, axis=1))) / escala
            )
    limites = [min(vuelos) - (muro - max_admitido), max(vuelos) - (muro - max_todo)]
    tabla = dict(
        (h, (a, b)) for h, a, b in modelo["z_y_rango_vuelo_seccion_menos_glb_m"]
    )
    # El perfil del render se guardó cada cuatro filas (~8,5 mm).
    np.testing.assert_allclose(tabla[z], limites, atol=0.01, rtol=0)

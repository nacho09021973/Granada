"""Qué mallas del GLB forman la silueta lateral del lado del paño 00, por cota.

Mismo corte que `silueta_glb_seccion.py`: solo y > 0 y x < apotema + 3 mm.
La silueta a una cota es el x máximo del material a esa cota, y su vuelo es
apotema − x. Aquí se aproxima con los vértices y con los cortes de las aristas
con cada plano de cota, y se apunta qué malla da el máximo. Con --franja, el
mismo perfil en un corte fino |y| <= franja por el centro del paño (machón).

Uso: .venv/bin/python scripts/diagnosticar_silueta_arranque.py [--glb RUTA] [--hasta 1.6]
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from alzado_ferrer_cupulines import leer

APOTEMA = 3.8657066822052
RECORTE = 0.003


def grupo(nombre):
    for prefijo in ("hilada_frente_", "cupulin_", "cupulilla_", "adaraja_", "sala_"):
        if nombre.startswith(prefijo):
            return prefijo.rstrip("_") if prefijo != "hilada_frente_" else nombre[:17]
    return nombre


def cortes(v, f, cotas, franja=None):
    """Puntos de las aristas que cruzan cada cota (y los vértices en la banda)."""
    a = np.concatenate([f[:, 0], f[:, 1], f[:, 2]])
    b = np.concatenate([f[:, 1], f[:, 2], f[:, 0]])
    za, zb = v[a, 2], v[b, 2]
    salida = []
    for z in cotas:
        m = (np.minimum(za, zb) <= z) & (np.maximum(za, zb) >= z) & (za != zb)
        t = (z - za[m]) / (zb[m] - za[m])
        p = v[a[m]] + t[:, None] * (v[b[m]] - v[a[m]])
        p = p[((p[:, 1] > 0) if franja is None else (np.abs(p[:, 1]) <= franja)) & (p[:, 0] < APOTEMA + RECORTE)]
        salida.append(p[:, 0].max() if len(p) else -np.inf)
    return np.array(salida)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--glb", type=Path, default=ROOT / "web/modelos/dos-hermanas.glb.gz")
    ap.add_argument("--desde", type=float, default=-0.2)
    ap.add_argument("--hasta", type=float, default=1.6)
    ap.add_argument("--paso", type=float, default=0.05)
    ap.add_argument("--salida", type=Path)
    ap.add_argument("--franja", type=float, help="en vez de la envolvente de y > 0, solo |y| <= franja (m): corte fino")
    a = ap.parse_args()
    cotas = np.round(np.arange(a.desde, a.hasta + 1e-9, a.paso), 4)
    mallas = leer(a.glb)
    por_malla = {k: cortes(v, f, cotas, a.franja) for k, (v, f) in mallas.items()}
    nombres = list(por_malla)
    x = np.array([por_malla[k] for k in nombres])
    filas = []
    for i, z in enumerate(cotas):
        orden = np.argsort(-x[:, i])
        primero = orden[0]
        fila = dict(z_m=float(z), vuelo_m=round(APOTEMA - float(x[primero, i]), 4), malla=nombres[primero],
                    siguientes=[[nombres[j], round(APOTEMA - float(x[j, i]), 4)] for j in orden[1:4]
                                if np.isfinite(x[j, i])])
        filas.append(fila)
        print(f"{z:+.2f}  {fila['vuelo_m']:6.3f}  {nombres[primero][:45]:45s}  "
              + "  ".join(f"{n[:28]} {v:.3f}" for n, v in fila["siguientes"][:2]))
    if a.salida:
        a.salida.write_text(json.dumps(dict(glb=str(a.glb.resolve().relative_to(ROOT)), franja_m=a.franja, filas=filas), indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()

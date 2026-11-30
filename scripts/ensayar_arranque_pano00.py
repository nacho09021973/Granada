"""Ensayo: arranque del campo en el sector del paño 00 llevado a la sección, en horizontal.

Opción 2 tras 0045. Es un ensayo sobre una copia y no cambia la visita.
`diagnosticar_silueta_arranque.py` muestra que la silueta baja la forman las
hiladas 01–15 y los cupulines, demasiado cerca del muro. Aquí se empuja hacia
el centro, en la dirección de la normal del paño 00 (−x), todo lo que se mueve
en 0045 (campo, cupulines, cierres, frentes del cupulín 00):

    x' = x − δ(z) · s(z) · w(θ)

- δ(z) = Vs(z) − Vm(z): vuelo de la silueta de la sección menos el del GLB a
  la misma cota (siluetas monótonas, media de lados y umbrales, suavizada);
- s(z): 0 bajo Z_BASE (la hilada 01 comparte vértices con los apoyos fijos
  hasta 0,203 m), sube con smoothstep hasta Z_PLENO y vuelve a 0 entre
  Z_FADE0 y Z_FADE1, donde empalma con el modelo sin tocar;
- w(θ): 1 hasta ±THETA_PLENO del eje del paño, 0 desde ±THETA_CERO.
Supuestos: la silueta de la sección es la envolvente de la cara (0043, con la
contradicción del remate abierta); la boca de los cupulines, por debajo de
Z_BASE..Z_PLENO, apenas se mueve y su pozo se inclina hacia dentro. Los
límites Z_* y THETA_* son elegidos, no medidos. Fuera del sector el modelo
queda como en 0043.
"""
import argparse
import gzip
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from alzado_ferrer_cupulines import leer
from ajustar_altura_por_vuelo import encuentros, escribir_glb, mueve

Z_BASE, Z_PLENO, Z_FADE0, Z_FADE1 = 0.21, 0.35, 1.2, 2.0
THETA_PLENO, THETA_CERO = 22.5, 45.0  # toda la cara; las hiladas corren paralelas al muro hasta la esquina
PASO = 0.005


def suave(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def vuelo_por_cota(perfil, zz):
    z, v = np.array([(a, b) for a, b in perfil if b is not None]).T
    orden = np.argsort(z)
    return np.interp(zz, z[orden], np.maximum.accumulate(v[orden]))


def delta(seccion, modelo, sigma, z_max):
    zz = np.arange(0, z_max + PASO, PASO)
    vs = np.mean([vuelo_por_cota(seccion["umbrales"][u][l]["perfil"], zz)
                  for u in seccion["umbrales"] for l in ("izquierdo", "derecho")], axis=0)
    vm = np.mean([vuelo_por_cota(p, zz) for p in modelo["perfiles"].values()], axis=0)
    d = gaussian_filter1d(vs - vm, sigma / PASO, mode="nearest")
    s = suave((zz - Z_BASE) / (Z_PLENO - Z_BASE)) * (1 - suave((zz - Z_FADE0) / (Z_FADE1 - Z_FADE0)))
    return dict(zz=zz, vs=vs, vm=vm, d=d, s=s)


def aplicar(p, c):
    theta = np.degrees(np.abs(np.arctan2(p[:, 1], p[:, 0])))
    w = 1 - suave((theta - THETA_PLENO) / (THETA_CERO - THETA_PLENO))
    dx = np.interp(p[:, 2], c["zz"], c["d"] * c["s"], left=0, right=0) * w
    q = p.copy()
    q[:, 0] -= dx
    return q


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--entrada", type=Path, default=ROOT / "web/modelos/dos-hermanas.glb.gz")
    ap.add_argument("--seccion", type=Path, default=ROOT / "datos/vuelo_seccion_cupula.json")
    ap.add_argument("--modelo", type=Path, default=ROOT / "datos/vuelo_modelo_silueta_cupula_0043.json")
    ap.add_argument("--salida", type=Path, default=ROOT / "build/ensayo_arranque/modelos")
    ap.add_argument("--informe", type=Path, default=ROOT / "datos/ensayo_arranque_pano00.json")
    ap.add_argument("--sigma", type=float, default=0.05, help="suavizado de δ en z (m)")
    a = ap.parse_args()
    seccion, modelo = (json.loads(q.read_text()) for q in (a.seccion, a.modelo))
    sha_entrada = hashlib.sha256(gzip.decompress(a.entrada.read_bytes())).hexdigest()
    assert modelo["sha256_glb_descomprimido"] == sha_entrada, "la silueta del modelo es de otro GLB"
    c = delta(seccion, modelo, a.sigma, Z_FADE1 + 0.1)
    mallas = leer(a.entrada)
    cambios = {}
    for k, (v, _) in mallas.items():
        if mueve(k):
            q = aplicar(v, c)
            if np.any(q != v):
                cambios[k] = q
    archivo, sha = escribir_glb(a.entrada, a.salida, cambios, mallas)
    releido = leer(archivo)
    for k, (v, f) in mallas.items():
        assert np.array_equal(f, releido[k][1])
        assert np.max(np.abs(cambios.get(k, v) - releido[k][0])) < 1e-5
    ficha = json.loads(a.entrada.with_name("dos-hermanas.json").read_text())
    ficha.update(sha256_glb=sha, bytes_gzip=archivo.stat().st_size,
                 ensayo_arranque=dict(script="scripts/ensayar_arranque_pano00.py", informe=str(a.informe.relative_to(ROOT))))
    (a.salida / "dos-hermanas.json").write_text(json.dumps(ficha, indent=2) + "\n")
    desplazamiento = {k: round(float(np.max(mallas[k][0][:, 0] - q[:, 0])), 4) for k, q in cambios.items()}
    tabla = [dict(z_m=round(float(z), 2), vuelo_seccion_m=round(float(vs), 3), vuelo_glb_m=round(float(vm), 3),
                  empuje_m=round(float(d * s), 3))
             for z, vs, vm, d, s in zip(c["zz"], c["vs"], c["vm"], c["d"], c["s"]) if abs(z * 10 - round(z * 10)) < 1e-6]
    informe = dict(
        entrada=str(a.entrada.relative_to(ROOT)), sha256_entrada=sha_entrada, salida=str(archivo.relative_to(ROOT)),
        sha256_salida=sha, sha256_script=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        parametros=dict(sigma_m=a.sigma, z_base_m=Z_BASE, z_pleno_m=Z_PLENO, z_fade_m=[Z_FADE0, Z_FADE1],
                        theta_pleno_grados=THETA_PLENO, theta_cero_grados=THETA_CERO),
        empuje_por_cota=tabla, mallas_movidas=len(cambios),
        desplazamiento_max_m=dict(sorted(desplazamiento.items(), key=lambda t: -t[1])[:12]),
        encuentros_abiertos=encuentros(mallas, cambios))
    a.informe.write_text(json.dumps(informe, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({k: informe[k] for k in ("empuje_por_cota", "mallas_movidas", "desplazamiento_max_m",
                                              "encuentros_abiertos")}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()

"""Ensayo: lleva el perfil del GLB al de la sección moviendo cada punto en perpendicular al perfil.

Continuación de 0045 y 0046, en las ocho caras y sobre una copia: no cambia la
visita. En el plano (vuelo v, cota z), Cm es la silueta lateral del GLB y Cs
la de la sección (siluetas monótonas, media de lados y umbrales). A cada punto
de Cm le corresponde el punto más cercano de Cs: el desplazamiento D = Cs − Cm
va en la normal de Cs. D se suaviza a lo largo de Cm. Cada vértice movido toma
la media de D en los puntos de Cm más cercanos a su (v, z), con pesos
gaussianos (SIGMA_VERTICE).

El componente horizontal se aplica en dirección radial, con magnitud
Dv / cos(θ − θ_cara) para que el vuelo respecto a la cara más cercana cambie
exactamente Dv: es continua en las esquinas. El vertical se aplica tal cual.
Supuestos declarados:
- s(z): 0 bajo Z_BASE (la hilada 01 comparte vértices con los apoyos fijos
  hasta 0,203 m) y pleno desde Z_PLENO;
- zona central (0050): el componente horizontal es 0 para r <= R_PLANTA[0]
  y sube con smoothstep hasta pleno en R_PLANTA[1]. Entre 0,2 y 0,9 m de radio
  la planta de 0043 coincidía con la ortofoto (0044) y la sección no llega a la
  clave; en 0047 la corona encogía un 60 % en planta. Con --sin-planta-centro
  se reproduce 0047 (reducción lineal con r solo dentro de r_tope ≈ 0,52 m);
- igual en las ocho caras y en los 16 sectores.
"""
import argparse
import gzip
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from alzado_ferrer_cupulines import leer
from ajustar_altura_por_vuelo import APOTEMA, encuentros, escribir_glb, mueve, vuelo

Z_BASE, Z_PLENO = 0.21, 0.35
R_PLANTA = (0.9, 1.3)
PASO = 0.01
SIGMA_VERTICE = 0.08
VECINOS = 24


def suave(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def curva(perfiles, paso=PASO):
    """Silueta media como polilínea (v, z) remuestreada por longitud de arco."""
    zz = np.arange(0, 6, 0.002)
    vs = []
    for perfil in perfiles:
        z, v = np.array([(a, b) for a, b in perfil if b is not None]).T
        orden = np.argsort(z)
        z, v = z[orden], np.maximum.accumulate(v[orden])
        vs.append(np.where(zz <= z.max(), np.interp(zz, z, v), np.nan))
    v = np.nanmean(vs, axis=0) if len(vs) > 1 else vs[0]
    ok = np.isfinite(v) & (zz >= 0)
    p = np.column_stack([v[ok], zz[ok]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    t = np.arange(0, s[-1], paso)
    return np.column_stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])])


def campo(seccion, modelo, sigma):
    cs = curva([seccion["umbrales"][u][l]["perfil"] for u in seccion["umbrales"] for l in ("izquierdo", "derecho")],
               paso=0.002)
    cm = curva(list(modelo["perfiles"].values()))
    _, i = cKDTree(cs).query(cm)
    d = cs[i] - cm
    d = np.column_stack([gaussian_filter1d(d[:, k], sigma / PASO, mode="nearest") for k in (0, 1)])
    return dict(cm=cm, cs=cs, d=d, arbol=cKDTree(cm), v_tope=float(cm[:, 0].max()))


def aplicar(p, c, planta_centro=True):
    v = vuelo(p)
    q = np.column_stack([v, p[:, 2]])
    dist, idx = c["arbol"].query(q, k=VECINOS)
    w = np.exp(-((dist - dist[:, :1]) ** 2) / (2 * SIGMA_VERTICE ** 2))
    w /= w.sum(axis=1, keepdims=True)
    d = np.einsum("nk,nkj->nj", w, c["d"][idx])
    s = suave((p[:, 2] - Z_BASE) / (Z_PLENO - Z_BASE))
    dv, dz = d[:, 0] * s, d[:, 1] * s
    r = np.hypot(p[:, 0], p[:, 1])
    theta = np.arctan2(p[:, 1], p[:, 0])
    cara = np.round(theta / (np.pi / 4)) * (np.pi / 4)
    dr = dv / np.cos(theta - cara)
    if planta_centro:
        dr *= suave((r - R_PLANTA[0]) / (R_PLANTA[1] - R_PLANTA[0]))
    else:
        r_tope = APOTEMA - c["v_tope"]
        dentro = r < r_tope
        dr[dentro] *= r[dentro] / r_tope
    dr = np.minimum(dr, 0.9 * r)  # nunca cruza el eje
    escala = np.where(r > 1e-9, (r - dr) / np.maximum(r, 1e-9), 1.0)
    out = p.copy()
    out[:, 0] *= escala
    out[:, 1] *= escala
    out[:, 2] += dz
    return out


def boca_cupulines(mallas, banda=0.05):
    """Centro en planta de los vértices más bajos de cada cupulín (aproximación de la boca)."""
    radios = []
    for k in sorted(mallas):
        if k.startswith("cupulin_"):
            v = mallas[k][0]
            bajo = v[v[:, 2] < v[:, 2].min() + banda]
            radios.append(float(np.hypot(*bajo[:, :2].mean(axis=0))))
    return dict(media_m=round(float(np.mean(radios)), 4), min_m=round(min(radios), 4), max_m=round(max(radios), 4),
                ortofoto_m=round(json.loads((ROOT / "datos/cupulines.json").read_text())["resultado"]["radio_m"], 4))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--entrada", type=Path, default=ROOT / "web/modelos/dos-hermanas.glb.gz")
    ap.add_argument("--seccion", type=Path, default=ROOT / "datos/vuelo_seccion_cupula.json")
    ap.add_argument("--modelo", type=Path, default=ROOT / "datos/vuelo_modelo_silueta_cupula_0043.json")
    ap.add_argument("--salida", type=Path, default=ROOT / "build/ensayo_perfil/modelos")
    ap.add_argument("--informe", type=Path, default=ROOT / "datos/ensayo_perfil_normal.json")
    ap.add_argument("--sigma", type=float, default=0.15, help="suavizado de D a lo largo del perfil (m)")
    ap.add_argument("--verificacion", type=Path, help="informe de comprobar_alturas_visita.py para la ficha")
    ap.add_argument("--encaje", type=Path, help="informe de comprobar_encaje_pano_glb.py para la ficha")
    ap.add_argument("--sin-planta-centro", action="store_true", help="reproduce 0047: la corona se mueve en planta")
    a = ap.parse_args()
    a.entrada, a.verificacion, a.encaje, a.salida, a.informe = (
        None if q is None else q.resolve() for q in (a.entrada, a.verificacion, a.encaje, a.salida, a.informe))
    seccion, modelo = (json.loads(q.read_text()) for q in (a.seccion, a.modelo))
    sha_entrada = hashlib.sha256(gzip.decompress(a.entrada.read_bytes())).hexdigest()
    assert modelo["sha256_glb_descomprimido"] == sha_entrada, "la silueta del modelo es de otro GLB"
    c = campo(seccion, modelo, a.sigma)
    mallas = leer(a.entrada)
    cambios = {k: aplicar(v, c, not a.sin_planta_centro) for k, (v, _) in mallas.items() if mueve(k)}
    archivo, sha = escribir_glb(a.entrada, a.salida, cambios, mallas)
    releido = leer(archivo)
    for k, (v, f) in mallas.items():
        assert np.array_equal(f, releido[k][1])
        assert np.max(np.abs(cambios.get(k, v) - releido[k][0])) < 1e-5
    ficha = json.loads(a.entrada.with_name("dos-hermanas.json").read_text())
    ficha.update(sha256_glb=sha, bytes_gzip=archivo.stat().st_size,
                 ensayo_perfil=dict(script="scripts/ensayar_perfil_normal.py", informe=str(a.informe.relative_to(ROOT))))
    if a.verificacion and a.verificacion.exists():
        control = json.loads(a.verificacion.read_text())
        if control["despues"]["sha256_glb"] == sha:
            ficha["controles_antes_del_ajuste"] = ficha.pop("comprobacion_boca", {})
            ficha["comprobacion_boca"] = dict(rayos_por_vista=4225, seguir_cupulin=control.get("seguir_cupulin", False),
                                              metodo="GLB importado; centro de la boca desplazado como el cupulín 00",
                                              antes=control["antes"]["boca"], despues=control["despues"]["boca"])
            ficha["verificacion_alturas"] = dict(
                archivo=str(a.verificacion.relative_to(ROOT)),
                sha256=hashlib.sha256(a.verificacion.read_bytes()).hexdigest(),
                cobertura=control["despues"]["cobertura"], sector=control["despues"]["sector"])
    if a.encaje and a.encaje.exists():
        ficha["verificacion_encaje"] = dict(archivo=str(a.encaje.relative_to(ROOT)),
                                            sha256=hashlib.sha256(a.encaje.read_bytes()).hexdigest())
    (a.salida / "dos-hermanas.json").write_text(json.dumps(ficha, indent=2) + "\n")

    grupos = {}
    for k, q in cambios.items():
        g = "hilada" if k.startswith("hilada_") else k.split("_")[0] if "_" in k else k
        v0 = mallas[k][0]
        dz = q[:, 2] - v0[:, 2]
        dr = np.hypot(v0[:, 0], v0[:, 1]) - np.hypot(q[:, 0], q[:, 1])
        e = grupos.setdefault(g, dict(mallas=0, vertices=0, dz_min_m=0.0, dz_max_m=0.0, hacia_eje_max_m=0.0,
                                      bajo_cero=0))
        e["mallas"] += 1
        e["vertices"] += len(q)
        e["dz_min_m"] = round(min(e["dz_min_m"], float(dz.min())), 4)
        e["dz_max_m"] = round(max(e["dz_max_m"], float(dz.max())), 4)
        e["hacia_eje_max_m"] = round(max(e["hacia_eje_max_m"], float(dr.max())), 4)
        e["bajo_cero"] += int(((q[:, 2] < 0) & (v0[:, 2] >= 0)).sum())
    muestras = [dict(v_m=round(float(p[0]), 3), z_m=round(float(p[1]), 3), dv_m=round(float(d[0]), 3),
                     dz_m=round(float(d[1]), 3)) for p, d in zip(c["cm"][::25], c["d"][::25])]
    informe = dict(
        entrada=str(a.entrada.relative_to(ROOT)), sha256_entrada=sha_entrada, salida=str(archivo.relative_to(ROOT)),
        sha256_salida=sha, sha256_script=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        parametros=dict(planta_centro=not a.sin_planta_centro, r_planta_m=list(R_PLANTA), sigma_m=a.sigma, sigma_vertice_m=SIGMA_VERTICE, vecinos=VECINOS, z_base_m=Z_BASE,
                        z_pleno_m=Z_PLENO, v_tope_glb_m=c["v_tope"]),
        desplazamiento_en_el_perfil=muestras, grupos=grupos,
        boca_cupulines=dict(antes=boca_cupulines(mallas), despues=boca_cupulines(releido)), encuentros_abiertos=encuentros(mallas, cambios))
    a.informe.write_text(json.dumps(informe, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({k: informe[k] for k in ("desplazamiento_en_el_perfil", "grupos", "encuentros_abiertos")},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()

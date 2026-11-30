"""Ensayo: baja la cúpula del GLB por distancia al muro hasta la silueta de la sección.

Opción 3 tras 0044. Es un ensayo sobre una copia y no cambia la visita.
Cada vértice de la cúpula (campo, cupulines, cierres) se mueve en vertical
dz(v) = Zs(v) − Zm(v), donde v = apotema − max_k(p·n_k) es su distancia al
muro más cercano del octógono. Zs y Zm son las cotas a las que la silueta
lateral de la sección y la del GLB alcanzan ese vuelo: la media de los dos
lados y los tres umbrales, con la silueta antes hecha monótona.
Supuestos declarados:
- la corrección depende solo de v, igual en los 16 sectores y en las esquinas;
- entre el borde interior de la cornisa (0,3205 m) y V_CAMPO, dz crece linealmente
  desde 0: la cornisa, el tambor y los vanos no se mueven;
- por encima del final de la silueta del GLB (r ≈ 0,52 m), la sección
  no cubre la clave. dz pasa linealmente en r al valor de la clave,
  con la clave de la sección a +4,529 m (borde de la lámina). Es una cota
  inferior y no está medida [UNVERIFIED].
Los vértices iguales en dos mallas reciben el mismo dz y siguen unidos. Se
cuentan los encuentros que se abren entre una malla movida y otra fija.

Modo `cota` (variante): en vez de desplazar por vuelo, reasigna cada altura
z' = g(z), con g(z) = Zs(Vm(z)): la cota de la sección que tiene el mismo
vuelo que la silueta del GLB a la altura z. g es monótona, así que las
hiladas siguen apiladas en el mismo orden y conservan su planta. Supuestos:
- bajo Z_BASE (0,21 m: la hilada 01 comparte vértices con los apoyos fijos hasta 0,203 m), g(z) = z;
- encima, g no baja de la recta Z_BASE + PENDIENTE·(z − Z_BASE): el apilado
  bajo se comprime en vez de aplastarse a grosor cero;
- g se suaviza en z (sigma) porque la silueta del GLB es escalonada por hiladas;
- desde la cota en que la silueta del GLB queda a 0,1 m de su vuelo máximo,
  g sube linealmente hasta Z_CLAVE_SECCION en la cota máxima del GLB [UNVERIFIED].
"""
import argparse
import gzip
import hashlib
import json
import struct
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from alzado_ferrer_cupulines import leer

APOTEMA = 3.8657066822052
NORMALES = np.radians(np.arange(8) * 45)  # paño 00 en +x
BORDE_CORNISA = 0.3205
V_CAMPO = 0.45
Z_CLAVE_SECCION = 4.529
PASO_V = 0.005
FIJAS = ("sala_", "tambor", "adaraja_", "Apoyo del paño")


def mueve(nombre):
    return not nombre.startswith(FIJAS)


def vuelo(p):
    n = np.c_[np.cos(NORMALES), np.sin(NORMALES)]
    return APOTEMA - (p[:, :2] @ n.T).max(axis=1)


def cota_por_vuelo(perfil, malla_v):
    """Cota mínima a la que la silueta (hecha monótona) alcanza cada vuelo."""
    z, v = np.array([(a, b) for a, b in perfil if b is not None]).T
    orden = np.argsort(z)
    z, v = z[orden], np.maximum.accumulate(v[orden])
    salida = np.full(len(malla_v), np.nan)
    dentro = malla_v <= v.max()
    salida[dentro] = z[np.searchsorted(v, malla_v[dentro], side="left")]
    return salida


def curva(seccion, modelo, sigma):
    malla = np.arange(0, APOTEMA, PASO_V)
    zs = np.nanmean([cota_por_vuelo(seccion["umbrales"][u][lado]["perfil"], malla)
                     for u in seccion["umbrales"] for lado in ("izquierdo", "derecho")], axis=0)
    zm = np.nanmean([cota_por_vuelo(p, malla) for p in modelo["perfiles"].values()], axis=0)
    v_tope = malla[np.isfinite(zm)].max()
    z_tope = float(np.nanmax(zm))
    dz = zs - zm
    validos = np.isfinite(dz) & (malla >= V_CAMPO)
    dz_campo = np.interp(malla, malla[validos], gaussian_filter1d(dz[validos], sigma / PASO_V))
    return dict(malla=malla, zs=zs, zm=zm, dz=dz_campo, v_tope=float(v_tope), z_tope=z_tope)


def aplicar(p, c):
    v = vuelo(p)
    r = np.hypot(p[:, 0], p[:, 1])
    dz = np.interp(v, c["malla"], c["dz"])
    rampa = (v > BORDE_CORNISA) & (v < V_CAMPO)
    dz[rampa] *= (v[rampa] - BORDE_CORNISA) / (V_CAMPO - BORDE_CORNISA)
    dz[v <= BORDE_CORNISA] = 0
    r_tope = APOTEMA - c["v_tope"]
    dz_tope = float(np.interp(c["v_tope"], c["malla"], c["dz"]))
    dz_clave = Z_CLAVE_SECCION - c["z_tope"]
    clave = r < r_tope
    dz[clave] = dz_clave + (dz_tope - dz_clave) * r[clave] / r_tope
    q = p.copy()
    q[:, 2] += dz
    return q


def mapa_cota(c, z_base, pendiente, sigma, paso=0.005):
    malla = c["malla"]
    ok_m, ok_s = np.isfinite(c["zm"]), np.isfinite(c["zs"])
    zm, vm = c["zm"][ok_m], malla[ok_m]
    zz = np.arange(0, c["z_tope"] + paso, paso)
    # Vm(z): mayor vuelo que la silueta del GLB alcanza a la cota z o por debajo.
    i = np.searchsorted(zm, zz, side="right") - 1
    v_de_z = np.where(i >= 0, vm[np.clip(i, 0, None)], 0.0)
    bruto = np.interp(v_de_z, malla[ok_s], c["zs"][ok_s])
    g = gaussian_filter1d(bruto, sigma / paso, mode="nearest")
    g = np.where(zz <= z_base, zz, np.maximum(g, z_base + pendiente * (zz - z_base)))
    z_t = float(zz[np.argmax(v_de_z >= c["v_tope"] - 0.1)])
    arriba = zz >= z_t
    g_t = float(np.interp(z_t, zz, g))
    g[arriba] = g_t + (Z_CLAVE_SECCION - g_t) * (zz[arriba] - z_t) / (c["z_tope"] - z_t)
    g = np.maximum.accumulate(g)
    return dict(zz=zz, g=g, z_t=z_t, z_base=z_base, pendiente_min=float(np.min(np.diff(g)) / paso))


def aplicar_cota(p, m):
    q = p.copy()
    q[:, 2] = np.interp(p[:, 2], m["zz"], m["g"], right=None)
    fuera = p[:, 2] > m["zz"][-1]
    q[fuera, 2] = m["g"][-1] + (p[fuera, 2] - m["zz"][-1])
    bajo = p[:, 2] <= m["z_base"]
    q[bajo, 2] = p[bajo, 2]
    return q


def escribir_glb(entrada, salida, cambios, mallas):
    original = gzip.decompress(entrada.read_bytes())
    n = struct.unpack_from("<I", original, 12)[0]
    j = json.loads(original[20:20 + n])
    binario = bytearray(original[28 + n:])

    def escribir_acceso(i, valores):
        acceso = j["accessors"][i]
        vista = j["bufferViews"][acceso["bufferView"]]
        assert acceso["componentType"] == 5126 and vista.get("byteStride", 12) == 12
        offset = vista.get("byteOffset", 0) + acceso.get("byteOffset", 0)
        datos = np.asarray(valores, dtype="<f4")
        binario[offset:offset + datos.nbytes] = datos.tobytes()
        if "min" in acceso:
            acceso["min"], acceso["max"] = datos.min(axis=0).tolist(), datos.max(axis=0).tolist()

    for nodo in j["nodes"]:
        nombre = nodo.get("name")
        if nombre not in cambios:
            continue
        nuevo, (_, f) = cambios[nombre], mallas[nombre]
        escala = np.array(nodo.get("scale", [1, 1, 1]))
        traslado = np.array(nodo.get("translation", [0, 0, 0]))
        offset = 0
        for prim in j["meshes"][nodo["mesh"]]["primitives"]:
            i = prim["attributes"]["POSITION"]
            cantidad = j["accessors"][i]["count"]
            local = (nuevo[offset:offset + cantidad][:, [0, 2, 1]] * [1, 1, -1] - traslado) / escala
            escribir_acceso(i, local)
            if "NORMAL" in prim["attributes"]:
                sel = f[(f.min(axis=1) >= offset) & (f.max(axis=1) < offset + cantidad)] - offset
                tri = local[sel]
                bruta = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
                normales = np.zeros_like(local)
                for k in range(3):
                    np.add.at(normales, sel[:, k], bruta)
                normales /= np.maximum(np.linalg.norm(normales, axis=1, keepdims=True), 1e-12)
                escribir_acceso(prim["attributes"]["NORMAL"], normales)
            offset += cantidad
    texto = json.dumps(j, separators=(",", ":")).encode()
    texto += b" " * ((-len(texto)) % 4)
    glb = struct.pack("<III", 0x46546C67, 2, 28 + len(texto) + len(binario))
    glb += struct.pack("<I4s", len(texto), b"JSON") + texto
    glb += struct.pack("<I4s", len(binario), b"BIN\0") + bytes(binario)
    salida.mkdir(parents=True, exist_ok=True)
    archivo = salida / "dos-hermanas.glb.gz"
    archivo.write_bytes(gzip.compress(glb, mtime=0))
    return archivo, hashlib.sha256(glb).hexdigest()


def encuentros(mallas, cambios, tol=1e-4):
    """Vértices que coincidían entre una malla movida y una fija y ahora se separan."""
    movidas = [k for k in mallas if k in cambios]
    fijas = [k for k in mallas if k not in cambios]
    arbol = cKDTree(np.vstack([mallas[k][0] for k in fijas]))
    resultado = {}
    for k in movidas:
        v = mallas[k][0]
        d, _ = arbol.query(v, distance_upper_bound=tol)
        juntos = np.isfinite(d)
        if juntos.any():
            separacion = np.abs(cambios[k][juntos, 2] - v[juntos, 2])
            resultado[k] = dict(compartidos=int(juntos.sum()), abiertos_1mm=int((separacion > 1e-3).sum()),
                                separacion_max_m=round(float(separacion.max()), 4))
    return resultado


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--entrada", type=Path, default=ROOT / "web/modelos/dos-hermanas.glb.gz")
    ap.add_argument("--seccion", type=Path, default=ROOT / "datos/vuelo_seccion_cupula.json")
    ap.add_argument("--modelo", type=Path, default=ROOT / "datos/vuelo_modelo_silueta_cupula_0043.json")
    ap.add_argument("--modo", choices=("vuelo", "cota"), default="vuelo")
    ap.add_argument("--salida", type=Path, help="por defecto build/ensayo_altura[_cota]/modelos")
    ap.add_argument("--informe", type=Path, help="por defecto datos/ensayo_altura_por_<modo>.json")
    ap.add_argument("--sigma", type=float, default=0.05, help="suavizado de dz en vuelo (m)")
    ap.add_argument("--sigma-cota", type=float, default=0.10, help="modo cota: suavizado de g en z (m)")
    ap.add_argument("--z-base", type=float, default=0.21, help="modo cota: cota bajo la que no se mueve nada (m)")
    ap.add_argument("--pendiente", type=float, default=0.30, help="modo cota: pendiente mínima de g sobre la base")
    a = ap.parse_args()
    a.salida = a.salida or ROOT / ("build/ensayo_altura/modelos" if a.modo == "vuelo" else "build/ensayo_altura_cota/modelos")
    a.informe = a.informe or ROOT / f"datos/ensayo_altura_por_{a.modo}.json"
    seccion, modelo = (json.loads(q.read_text()) for q in (a.seccion, a.modelo))
    sha_entrada = hashlib.sha256(gzip.decompress(a.entrada.read_bytes())).hexdigest()
    assert modelo["sha256_glb_descomprimido"] == sha_entrada, "la silueta del modelo es de otro GLB"
    c = curva(seccion, modelo, a.sigma)
    mallas = leer(a.entrada)
    if a.modo == "vuelo":
        cambios = {k: aplicar(v, c) for k, (v, _) in mallas.items() if mueve(k)}
    else:
        mc = mapa_cota(c, a.z_base, a.pendiente, a.sigma_cota)
        cambios = {k: aplicar_cota(v, mc) for k, (v, _) in mallas.items() if mueve(k)}
    archivo, sha = escribir_glb(a.entrada, a.salida, cambios, mallas)
    releido = leer(archivo)
    for k, (v, f) in mallas.items():
        assert np.array_equal(f, releido[k][1])
        assert np.max(np.abs(cambios.get(k, v) - releido[k][0])) < 1e-5
    ficha = json.loads(a.entrada.with_name("dos-hermanas.json").read_text())
    ficha.update(sha256_glb=sha, bytes_gzip=archivo.stat().st_size,
                 ensayo_altura=dict(script="scripts/ajustar_altura_por_vuelo.py", informe=str(a.informe.relative_to(ROOT))))
    (a.salida / "dos-hermanas.json").write_text(json.dumps(ficha, indent=2) + "\n")

    grupos = {}
    for k, q in cambios.items():
        g = "hilada" if k.startswith("hilada_") else k.split("_")[0] if "_" in k else k
        dz = q[:, 2] - mallas[k][0][:, 2]
        e = grupos.setdefault(g, dict(mallas=0, vertices=0, dz_min_m=0.0, dz_max_m=-9.0, bajo_cero=0))
        e["mallas"] += 1
        e["vertices"] += len(q)
        e["dz_min_m"] = round(min(e["dz_min_m"], float(dz.min())), 4)
        e["dz_max_m"] = round(max(e["dz_max_m"], float(dz.max())), 4)
        e["bajo_cero"] += int(((q[:, 2] < 0) & (mallas[k][0][:, 2] >= 0)).sum())
    tabla = [dict(vuelo_m=round(float(v), 2), z_seccion_m=round(float(zs), 3), z_glb_m=round(float(zm), 3),
                  dz_m=round(float(d), 3))
             for v, zs, zm, d in zip(c["malla"], c["zs"], c["zm"], c["dz"])
             if abs(v * 4 - round(v * 4)) < 1e-6 and v >= V_CAMPO - 0.2 and np.isfinite(zm)]
    informe = dict(modo=a.modo,
        entrada=str(a.entrada.relative_to(ROOT)), sha256_entrada=sha_entrada, salida=str(archivo.relative_to(ROOT)),
        sha256_salida=sha, sha256_script=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        seccion=str(a.seccion.relative_to(ROOT)), modelo=str(a.modelo.relative_to(ROOT)),
        parametros=dict(sigma_m=a.sigma, borde_cornisa_m=BORDE_CORNISA, v_campo_m=V_CAMPO,
                        z_clave_seccion_m=Z_CLAVE_SECCION, v_tope_glb_m=c["v_tope"], z_tope_glb_m=c["z_tope"]),
        dz_por_vuelo=tabla if a.modo == "vuelo" else None,
        cota_nueva=None if a.modo == "vuelo" else dict(
            parametros=dict(sigma_m=a.sigma_cota, z_base_m=a.z_base, pendiente=a.pendiente, z_inicio_clave_m=mc["z_t"]),
            pendiente_min=round(mc["pendiente_min"], 3),
            tabla=[dict(z_glb_m=round(float(z), 2), z_nueva_m=round(float(g), 3))
                   for z, g in zip(mc["zz"], mc["g"]) if abs(z * 4 - round(z * 4)) < 1e-6]),
        grupos=grupos, encuentros_abiertos=encuentros(mallas, cambios))
    a.informe.write_text(json.dumps(informe, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(dict(dz_por_vuelo=tabla, grupos=grupos, encuentros=informe["encuentros_abiertos"]),
                     indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()

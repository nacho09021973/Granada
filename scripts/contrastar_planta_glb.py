"""Contrasta las juntas entre hiladas visibles del GLB con la ortofoto de AA-415_23 p. 1.

La medida es el gradiente medio de luminancia de la foto en el punto medio
entre dos primeros impactos en hiladas distintas. Se muestrean los mismos
puntos con giros y desplazamientos radiales, sin volver a ajustar el centro.
"""

import argparse
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_gradient_magnitude, map_coordinates
from analizar_sombra_niveles import mediana_disco

ROOT = Path(__file__).resolve().parents[1]
DATOS = ROOT / "datos"
PREVIAS = ROOT / "renders/previas/0044"
# AA-415_23, p. 1, flujos 4 y 8. Xop1 ocupa 8166 × 8107 unidades
# de dibujo y la barra de 10 m va de x=4168 a x=13617.
PX_M = np.array([4083 / 8166, 4054 / 8107]) * ((13617 - 4168) / 10)
ZONAS = {"central": (0.2, 0.9), "cuerpo": (0.9, 2.7), "exterior": (2.7, 3.5)}
GIROS = (-22.5, -11.25, 11.25, 22.5)
DESPLAZAMIENTOS = (-0.10, -0.05, 0.05, 0.10)


def juntas(eje, hiladas):
    """Coordenadas métricas de los puntos medios. Y crece hacia arriba."""
    puntos = []
    for fila, col in ((0, 1), (1, 0)):
        alto, ancho = np.array(hiladas.shape) - [fila, col]
        a, b = hiladas[:alto, :ancho], hiladas[fila:, col:]
        i, j = np.nonzero((a > 0) & (b > 0) & (a != b))
        puntos.append(
            np.column_stack(
                ((eje[j] + eje[j + col]) / 2, -(eje[i] + eje[i + fila]) / 2)
            )
        )
    return np.vstack(puntos)


def pixeles(xy, centro):
    return centro + xy * PX_M * [1, -1]


def medir(puntos, gradiente, centro, reduccion):
    r = np.linalg.norm(puntos, axis=1)

    def media(xy):
        # Centros de píxel tras la reducción Pillow, con el tamaño efectivo de cada eje.
        uv = (pixeles(xy, centro) + 0.5) / reduccion - 0.5
        valores = map_coordinates(
            gradiente, uv.T[::-1], order=1, mode="constant", cval=np.nan
        )
        if not np.isfinite(valores).all():
            raise ValueError("El control sale del encuadre de la ortofoto")
        return round(float(valores.mean()), 5)

    salida = {}
    for zona, (lo, hi) in ZONAS.items():
        sel = (r >= lo) & (r < hi)
        muestra = puntos[sel]
        if not len(muestra):
            raise ValueError(f"Sin juntas muestreadas en {zona}")
        giro = {}
        for grados in GIROS:
            a = np.deg2rad(grados)
            rotacion = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
            giro[str(grados)] = media(muestra @ rotacion.T)
        radial = {
            str(d): media(muestra * (1 + d / r[sel, None])) for d in DESPLAZAMIENTOS
        }
        salida[zona] = dict(
            puntos=len(muestra),
            registrado=media(muestra),
            giro_grados=giro,
            radial_m=radial,
        )
    return salida


def control_cupulines(eje, grupos, nombres, foto, centro):
    """En los pozos exteriores se espera menos luz que entre dos pozos."""
    gris = np.asarray(foto.convert("L"))
    medidas = []
    for i, nombre in enumerate(nombres):
        if not nombre.startswith("cupulin_"):
            continue
        filas, cols = np.nonzero(grupos == i)
        if not len(cols):
            raise ValueError(f"Sin impactos sobre {nombre}")
        xy = np.array([eje[cols].mean(), -eje[filas].mean()])
        r = np.linalg.norm(xy)
        fase = np.arctan2(xy[1], xy[0])
        valores = []
        for angulo in fase + np.deg2rad([0, -11.25, 11.25]):
            uv = pixeles(r * np.array([np.cos(angulo), np.sin(angulo)]), centro)
            valores.append(mediana_disco(gris, *uv, radio=30))
        medidas.append(
            dict(
                malla=str(nombre),
                centro_impactos_m=xy.tolist(),
                mediana_gris=valores[0],
                control_menos_11_25=valores[1],
                control_mas_11_25=valores[2],
            )
        )
    if len(medidas) != 16:
        raise ValueError("Se esperaban los dieciséis cupulines de la visita")
    return medidas


def lamina(foto, eje, cotas, puntos, centro, destino):
    # Paneles con los mismos centros de píxel y la misma escala.
    u, v = np.meshgrid(centro[0] + eje * PX_M[0], centro[1] + eje * PX_M[1])
    rgb = np.asarray(foto.convert("RGB"))
    muestra = np.stack(
        [map_coordinates(c, [v, u], order=1) for c in rgb.transpose(2, 0, 1)], axis=2
    )
    radio = np.hypot(eje[:, None], eje[None, :])
    muestra[radio > 3.6] = 245
    base = Image.fromarray(muestra)
    mezcla = base.copy()
    paso = eje[1] - eje[0]
    marcas = ImageDraw.Draw(mezcla)
    for x, y in puntos:
        marcas.point(((x - eje[0]) / paso, (-y - eje[0]) / paso), fill="#00f0de")
    dy, dx = np.gradient(cotas, paso)
    tono = (0.9 + 0.38 * dx - 0.22 * dy) / np.sqrt(1 + dx**2 + dy**2)
    yeso = np.where(np.isfinite(tono), 95 + 150 * np.clip(tono, -0.5, 1), 42)
    yeso[radio > 3.6] = 245
    paneles = (base, Image.fromarray(yeso.astype("uint8")), mezcla)
    lado = 630
    hoja = Image.new("RGB", (3 * lado, lado + 70), "#f5f5f5")
    d = ImageDraw.Draw(hoja)
    try:
        letra = ImageFont.truetype("DejaVuSans.ttf", size=18)
    except OSError:
        letra = ImageFont.load_default(size=18)
    for i, (panel, titulo) in enumerate(
        zip(
            paneles,
            (
                "Almagro · AA-415_23 p. 1",
                "GLB 0043 · relieve desde la sala",
                "Juntas entre hiladas sobre la ortofoto",
            ),
        )
    ):
        hoja.paste(panel.resize((lado, lado), Image.Resampling.LANCZOS), (i * lado, 38))
        d.text((i * lado + 12, 5), titulo, fill="black", font=letra)
    d.text(
        (12, lado + 40),
        "Diámetro proyectado 7,20 m. En turquesa, cambios de hilada entre rayos vecinos. Lámina de trabajo local.",
        font=letra,
        fill="black",
    )
    destino.parent.mkdir(parents=True, exist_ok=True)
    hoja.save(destino)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--planta", type=Path, default=PREVIAS / "planta_glb.npz")
    ap.add_argument("--glb", type=Path, default=ROOT / "web/modelos/dos-hermanas.glb.gz")
    ap.add_argument(
        "--salida", type=Path, default=DATOS / "contraste_planta_glb_0043.json"
    )
    ap.add_argument("--previa", type=Path, default=PREVIAS / "contraste_planta.png")
    args = ap.parse_args()
    registro = json.loads((DATOS / "cupulines.json").read_text())
    fuente = ROOT / registro["fuente"]["ruta"]
    sha_foto = hashlib.sha256(fuente.read_bytes()).hexdigest()
    glb = args.glb
    sha_glb = hashlib.sha256(gzip.decompress(glb.read_bytes())).hexdigest()
    with np.load(args.planta) as planta:
        if (
            sha_glb != str(planta["sha256_glb"])
            or sha_foto != registro["fuente"]["sha256"]
        ):
            raise ValueError(
                "El registro, la foto o la proyección corresponden a otra entrada"
            )
        eje, cotas = planta["eje_m"], planta["z_m"]
        nombres, grupos = planta["nombres"], planta["grupos"]
        numeros = [
            int(n.split("_")[2]) if n.startswith("hilada_frente_") else 0
            for n in nombres
        ]
        # El último elemento se asigna a los rayos que salen por una rendija (-1).
        hiladas = np.array([*numeros, 0])[grupos]
    centro = np.array(registro["metodo"]["centro_px"])
    foto = Image.open(fuente)
    reducida = foto.convert("L").resize(
        tuple(n // 4 for n in foto.size), Image.Resampling.LANCZOS
    )
    reduccion = np.array(foto.size) / reducida.size
    resolucion = PX_M / reduccion
    informe = dict(
        fuente=f"{registro['fuente']['ruta']} (AA-415_23, p. 1)",
        sha256_foto=sha_foto,
        sha256_glb=sha_glb,
        centro_px=centro.tolist(),
        px_por_m_xy=PX_M.tolist(),
        radios_m=ZONAS,
        medida="Media del módulo del gradiente de luminancia (0–255) por píxel de la foto reducida. Comparar dentro de cada escala.",
        control_cupulines=control_cupulines(eje, grupos, nombres, foto, centro),
        resultados=[],
    )
    for salto in (1, 2):
        puntos = juntas(eje[::salto], hiladas[::salto, ::salto])
        if salto == 1:
            lamina(foto, eje, cotas, puntos, centro, args.previa)
        for sigma in (0.01, 0.02):
            gradiente = gaussian_gradient_magnitude(
                np.asarray(reducida, dtype=float), sigma * resolucion[::-1]
            )
            informe["resultados"].append(
                dict(
                    paso_rayos_m=round(float((eje[1] - eje[0]) * salto), 5),
                    sigma_foto_m=sigma,
                    zonas=medir(puntos, gradiente, centro, reduccion),
                )
            )
    args.salida.write_text(
        json.dumps(informe, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
    print(args.salida, args.previa)


if __name__ == "__main__":
    main()

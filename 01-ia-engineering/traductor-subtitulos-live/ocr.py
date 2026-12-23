"""Lectura de subtitulos en pantalla mediante OCR.

El motor es RapidOCR con PP-OCRv6, que viene dentro del paquete: no descarga
nada. Respecto a la version anterior (PP-OCRv4) separa bien las palabras en
ingles, que era la falla mas comun ("WEHAVEFIVEMINUTES").

El detector trabaja con el lado LARGO de la imagen. Por defecto RapidOCR amplia
hasta que el lado CORTO mida 736 px, y una franja de subtitulos es ancha y baja:
la ampliaba unas 4 veces y tardaba 2.8 s por imagen.
"""

from __future__ import annotations

import os
import re

import cv2
import numpy as np

# Ancho de trabajo del detector. Se midieron 672, 736, 832 y 960: 736 leyo mejor.
LADO_DETECCION = 736


def _hilos_por_defecto() -> int:
    """6 hilos rinden mejor que 12: el hyperthreading se estorba a si mismo."""
    return max(1, min(6, (os.cpu_count() or 4)))


def preprocesar(frame: np.ndarray, lado: int = LADO_DETECCION) -> np.ndarray:
    """Amplia la region cuando es chica, por ejemplo un stream en ventana.

    Se mantiene en color: binarizar empeora el resultado sobre fondos claros.
    """
    alto, ancho = frame.shape[:2]
    if ancho <= 0:
        return frame
    escala = min(lado / float(max(ancho, alto)), 3.0)
    if escala <= 1.0:
        return frame
    return cv2.resize(
        frame, None, fx=escala, fy=escala, interpolation=cv2.INTER_CUBIC
    )


def ordenar(detecciones, ancho: float, umbral: float) -> tuple[str, list]:
    """Junta las cajas detectadas en renglones, en orden de lectura.

    Devuelve el texto y las cajas usadas. Los renglones van separados por un salto
    de linea, porque el traductor necesita saber donde empieza cada uno. Descarta lo que no parece subtitulo:
    lecturas dudosas, cifras sueltas y textos de otro tamano, como marcas de
    agua o nombres de canal.
    """
    cajas = []
    for caja, texto, puntaje in detecciones:
        texto = (texto or "").strip()
        if not texto or float(puntaje) < umbral:
            continue
        p = np.asarray(caja, dtype=float)
        x0, x1 = p[:, 0].min(), p[:, 0].max()
        y0, y1 = p[:, 1].min(), p[:, 1].max()
        cajas.append((y0, x0, y1 - y0, x1, texto))
    if not cajas:
        return "", []

    cajas.sort()
    renglones: list[list[tuple]] = []
    for c in cajas:
        previo = renglones[-1] if renglones else None
        if previo and abs((c[0] + c[2] / 2) - (previo[0][0] + previo[0][2] / 2)) <= (
            0.5 * max(c[2], previo[0][2])
        ):
            previo.append(c)
        else:
            renglones.append([c])

    filas = []
    for fila in renglones:
        fila.sort(key=lambda c: c[1])
        texto = " ".join(c[4] for c in fila)
        filas.append((max(c[2] for c in fila), fila[0][1], fila[-1][3], texto, fila))

    # El subtitulo es la fila con mas letras; las demas deben parecerse en
    # altura y compartir el centro horizontal.
    letras = lambda t: len(re.findall(r"[A-Za-z]", t))  # noqa: E731
    alto, x0, x1, principal, _ = max(filas, key=lambda f: letras(f[3]))
    if letras(principal) < 2:
        return "", []
    centro = (x0 + x1) / 2
    buenas = [
        (t, fila) for a, i, d, t, fila in filas
        if letras(t) >= 2
        and 0.6 <= a / alto <= 1.6
        and (abs((i + d) / 2 - centro) <= 0.18 * ancho or abs(i - x0) <= 0.05 * ancho)
    ]
    usadas = [(c[1], c[0], c[3], c[0] + c[2]) for _, fila in buenas for c in fila]
    return "\n".join(t for t, _ in buenas), usadas


class LectorSubtitulos:
    """Lee el texto de un frame. Decidir si es nuevo le toca a seguimiento.py."""

    def __init__(self, umbral_confianza: float = 0.5, hilos: int | None = None):
        from rapidocr import RapidOCR

        self._motor = RapidOCR(
            params={
                "Global.use_cls": False,  # los subtitulos nunca vienen al reves
                "Global.log_level": "error",
                "Det.limit_type": "max",
                "Det.limit_side_len": LADO_DETECCION,
                "EngineConfig.onnxruntime.intra_op_num_threads": hilos
                or _hilos_por_defecto(),
            }
        )
        self.umbral_confianza = umbral_confianza
        self.cajas: list[tuple[int, int, int, int]] = []  # de la ultima lectura

    def leer(self, frame: np.ndarray) -> str:
        """Texto del subtitulo, un renglon por linea; "" si no hay."""
        self.cajas = []
        imagen = preprocesar(frame)
        r = self._motor(imagen)
        if r is None or r.boxes is None:
            return ""
        texto, cajas = ordenar(
            zip(r.boxes, r.txts, r.scores), imagen.shape[1], self.umbral_confianza
        )
        escala = frame.shape[1] / imagen.shape[1]
        self.cajas = [tuple(max(0, int(v * escala)) for v in c) for c in cajas]
        return texto

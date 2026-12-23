"""Decide que hacer con cada lectura del OCR: linea nueva, correccion o fin.

Un subtitulo dura unos 3 s, o sea unas 9 capturas. Traducir cada lectura
llenaria la pantalla de repetidos, y comparar solo con la anterior no basta:
si el OCR falla una vez, o el texto entra con un desvanecido, la misma linea
se tomaria como nueva.
"""

from __future__ import annotations

import re
import unicodedata
from difflib import SequenceMatcher

import numpy as np

NUEVA = "nueva"        # subtitulo distinto: agrega una linea
CORRIGE = "corrige"    # mismo subtitulo, mejor leido o mas completo: la reemplaza
FIN = "fin"            # ya no hay subtitulo en pantalla

_NO_ALFANUM = re.compile(r"[^a-z0-9]+")


def normalizar(texto: str) -> str:
    """Version para comparar lecturas: sin acentos, signos ni espacios."""
    texto = unicodedata.normalize("NFKD", texto.lower())
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return _NO_ALFANUM.sub("", texto)


def parecido(a: str, b: str) -> float:
    return SequenceMatcher(None, a, b, autojunk=False).ratio() if a and b else 0.0


class Seguimiento:
    def __init__(self, umbral: float = 0.80, vacios_para_fin: int = 2):
        self.umbral = umbral
        self.vacios_para_fin = vacios_para_fin
        self.reiniciar()

    def reiniciar(self) -> None:
        self._texto = ""       # subtitulo actual, tal como se leyo
        self._norm = ""
        self._vacios = 0
        self._terminado = True

    def procesar(self, lectura: str) -> tuple[str, str] | None:
        """Devuelve (evento, texto) o None si no cambia nada."""
        norm = normalizar(lectura)
        if len(norm) < 2:
            self._vacios += 1
            if not self._terminado and self._vacios >= self.vacios_para_fin:
                self._terminado = True
                return FIN, ""
            return None

        # La misma linea puede volver a aparecer mas tarde; solo se ignora si
        # paso poco tiempo (una lectura fallida o un parpadeo).
        reciente = self._vacios <= self.vacios_para_fin
        self._vacios = 0
        if self._norm and reciente:
            crece = len(norm) > len(self._norm) and norm.startswith(self._norm[:-2] or " ")
            if crece or parecido(self._norm, norm) >= self.umbral:
                self._terminado = False
                # Solo se vuelve a traducir si la lectura nueva trae mas texto.
                if len(norm) > len(self._norm):
                    self._texto, self._norm = lectura, norm
                    return CORRIGE, lectura
                return None
            lectura_nueva = self._quitar_desplazado(lectura)
        else:
            lectura_nueva = lectura

        self._texto, self._norm = lectura, norm
        self._terminado = False
        return NUEVA, lectura_nueva

    def _quitar_desplazado(self, lectura: str) -> str:
        """Subtitulos que suben: el renglon de abajo pasa arriba y entra otro."""
        antes, ahora = self._texto.split("\n"), lectura.split("\n")
        if len(ahora) > 1 and parecido(normalizar(antes[-1]), normalizar(ahora[0])) >= 0.85:
            return "\n".join(ahora[1:])
        return lectura


class DetectorCambio:
    """Evita el OCR cuando el subtitulo en pantalla sigue siendo el mismo.

    El video de fondo se mueve, asi que no sirve comparar el frame completo. Se
    comparan solo los pixeles de las letras, que se quedan quietos.
    """

    def __init__(self, umbral: float = 12.0, max_seguidos: int = 3):
        self.umbral = umbral
        self.max_seguidos = max_seguidos  # por si aparece otro renglon
        self.olvidar()

    def olvidar(self) -> None:
        self._mascara = None
        self._valores = None
        self._seguidos = 0

    def recordar(self, frame: np.ndarray, cajas) -> None:
        """Guarda las letras (lo mas claro dentro de cada caja leida)."""
        self.olvidar()
        if not cajas:
            return
        gris = frame.max(axis=2)
        mascara = np.zeros(gris.shape, bool)
        for x0, y0, x1, y1 in cajas:
            zona = gris[y0:y1, x0:x1]
            if zona.size:
                corte = max(float(np.percentile(zona, 80)), 150.0)
                mascara[y0:y1, x0:x1] |= zona >= corte
        if mascara.sum() >= 80:
            self._mascara = mascara
            self._valores = gris[mascara].astype(np.int16)

    def sigue_igual(self, frame: np.ndarray) -> bool:
        if self._mascara is None or self._seguidos >= self.max_seguidos:
            return False
        if frame.shape[:2] != self._mascara.shape:
            return False
        actual = frame.max(axis=2)[self._mascara].astype(np.int16)
        if float(np.abs(actual - self._valores).mean()) > self.umbral:
            return False
        self._seguidos += 1
        return True

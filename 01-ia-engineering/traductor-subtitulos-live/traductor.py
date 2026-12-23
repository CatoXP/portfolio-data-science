"""Traduccion ingles -> espanol sin conexion.

Usa el modelo en->es de Argos Translate directamente sobre CTranslate2 y
SentencePiece. No se importa `argostranslate`: para separar oraciones carga
Stanza y PyTorch (~500 MB de memoria) y consulta un servidor cada vez que
arranca. Aqui las oraciones las separa texto.py.
"""

from __future__ import annotations

import os
from collections import OrderedDict
from pathlib import Path

from texto import separar, unir

MAX_CACHE = 500


def carpeta_modelos() -> Path:
    """Donde Argos Translate guarda sus paquetes."""
    if os.environ.get("ARGOS_PACKAGES_DIR"):
        return Path(os.environ["ARGOS_PACKAGES_DIR"])
    datos = os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share"
    return Path(datos) / "argos-translate" / "packages"


def buscar_modelo() -> Path:
    """Carpeta del modelo en->es."""
    for carpeta in sorted(carpeta_modelos().glob("*en_es*"), reverse=True):
        if (carpeta / "model" / "model.bin").exists():
            return carpeta
    raise FileNotFoundError(
        "No encontré el modelo de traducción. Corre: python instalar_modelo.py"
    )


class TraductorOffline:
    """Traduce un subtitulo completo, con sus turnos y oraciones."""

    motor = "Argos"

    def __init__(self, hilos: int | None = None, haz: int = 2):
        import ctranslate2
        import sentencepiece

        carpeta = buscar_modelo()
        self._piezas = sentencepiece.SentencePieceProcessor(
            model_file=str(carpeta / "sentencepiece.model")
        )
        self._modelo = ctranslate2.Translator(
            str(carpeta / "model"), device="cpu", compute_type="int8",
            inter_threads=1, intra_threads=hilos or min(4, os.cpu_count() or 4),
        )
        self._haz = haz  # 2 tradujo igual que 4 y 8, en menos tiempo
        self._cache: OrderedDict[str, str] = OrderedDict()
        self._traducir_oraciones(["Hello."])  # la primera linea real no espera

    def _traducir_oraciones(self, oraciones: list[str]) -> list[str]:
        faltan = [o for o in dict.fromkeys(oraciones) if o not in self._cache]
        if faltan:
            salida = self._modelo.translate_batch(
                [self._piezas.encode(o, out_type=str) for o in faltan],
                beam_size=self._haz,
                length_penalty=0.2,
                replace_unknowns=True,
                max_decoding_length=200,
            )
            for oracion, r in zip(faltan, salida):
                self._cache[oracion] = self._piezas.decode(r.hypotheses[0]).strip()
        resultado = [self._cache[o] for o in oraciones]
        while len(self._cache) > MAX_CACHE:
            self._cache.popitem(last=False)
        return resultado

    def traducir(self, texto: str) -> str:
        """Devuelve la traduccion, o "" si el subtitulo no tiene dialogo."""
        turnos = separar(texto or "")
        if not turnos:
            return ""
        planas = [o for t in turnos for o in t.oraciones]
        listas = iter(self._traducir_oraciones(planas))
        return unir(turnos, [[next(listas) for _ in t.oraciones] for t in turnos])

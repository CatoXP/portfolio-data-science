"""Preparacion del texto antes de traducir.

El modelo traduce bien frases normales, pero falla con la forma en que vienen
escritos muchos subtitulos. Medido con la version anterior:

    WHERE DID YOU PUT THE KEYS?   ->  ¿Dónde pusiste los pantalones?
    - Who's there? - It's me.     ->  - ¿Quién está ahí?      (falta un turno)
    [thunder rumbling]            ->  [Trueno retuyendo]

Aqui cada subtitulo se separa en turnos y oraciones, se quita lo que no es
dialogo y las mayusculas sostenidas pasan a escritura normal. No depende de
ningun modelo, asi que se puede probar solo (ver pruebas/).
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# Descripciones de sonido: [door creaks], (sighs), *laughs*
_SONIDO = re.compile(r"\[[^\]]*\]|\([^)]*\)|\*[^*]+\*|\{[^}]*\}")
_NOTAS = re.compile(r"[♪♫♬#]+")
_ES_MUSICA = re.compile(
    r"\b(music|song|singing|playing|humming|theme|instrumental|melody)\b", re.I
)
# Quien habla: "MARCUS: ..." al inicio del renglon, en mayusculas.
_HABLANTE = re.compile(r"^\s*([A-Z][A-Z0-9 .'&-]{1,24}):\s*(?=\S)")
# Guion de dialogo al inicio, o despues de cerrar una oracion.
_GUION = re.compile(r"(?:^|(?<=[.!?…\"'])\s*|\n)\s*[-–—]\s*(?=[\w\"'¿¡\[(])")
_FIN_ORACION = re.compile(r"(?<=[.!?…])[\"']?\s+(?=[\"'(]?[A-Z0-9])")
_ABREVIATURA = re.compile(
    r"\b(?:Mr|Mrs|Ms|Dr|Prof|Sr|Jr|St|Sgt|Lt|Capt|Col|Gen|No|vs|etc|[A-Z])\.$"
)
_YO = re.compile(r"\bi\b(?=$|[ ,.!?;:]|['’](?:m|ll|ve|d)\b)")

_GENERICOS = {
    "MAN": "Hombre", "WOMAN": "Mujer", "BOY": "Niño", "GIRL": "Niña",
    "NARRATOR": "Narrador", "VOICE": "Voz", "ALL": "Todos", "BOTH": "Ambos",
    "CROWD": "Multitud", "DETECTIVE": "Detective", "DOCTOR": "Doctor",
    "NURSE": "Enfermera", "OFFICER": "Oficial", "SOLDIER": "Soldado",
    "TEACHER": "Maestro", "DRIVER": "Conductor", "REPORTER": "Reportero",
}


@dataclass
class Turno:
    """Lo que dice una persona dentro de un subtitulo."""

    oraciones: list[str]
    hablante: str = ""
    guion: bool = False


def sin_mayusculas_sostenidas(texto: str) -> str:
    """'GET DOWN! I SAID NOW.' -> 'Get down! I said now.'

    Solo actua si casi todas las letras son mayusculas; las siglas dentro de una
    frase normal se quedan igual.
    """
    letras = [c for c in texto if c.isalpha()]
    if len(letras) < 4 or sum(c.isupper() for c in letras) / len(letras) < 0.8:
        return texto
    bajo = _YO.sub("I", texto.lower())
    return re.sub(
        r"(^[^a-z]*|[.!?…][\"']?\s+[\"']?)([a-z])",
        lambda m: m.group(1) + m.group(2).upper(),
        bajo,
    )


def _oraciones(texto: str) -> list[str]:
    partes: list[str] = []
    for trozo in _FIN_ORACION.split(texto):
        trozo = trozo.strip()
        if not trozo:
            continue
        if partes and _ABREVIATURA.search(partes[-1]):
            partes[-1] += " " + trozo
        else:
            partes.append(trozo)
    return partes


def separar(texto: str) -> list[Turno]:
    """Convierte un subtitulo en turnos listos para traducir.

    Devuelve una lista vacia cuando no hay dialogo (solo sonido o musica).
    """
    renglones = []
    for renglon in texto.split("\n"):
        if _NOTAS.search(renglon) and _ES_MUSICA.search(renglon):
            continue
        renglones.append(_NOTAS.sub(" ", renglon))
    texto = _SONIDO.sub(" ", "\n".join(renglones))

    # El OCR a veces pierde el segundo guion: si el primer renglon trae guion y
    # cierra su oracion, el siguiente es el otro turno.
    texto = re.sub(
        r"^(\s*[-–—][^\n]*[.!?…][\"']?)\s*\n(?=\s*[A-Z])", r"\1\n- ", texto
    )
    trozos = _GUION.split(texto)
    con_guion = len(trozos) > 1
    turnos: list[Turno] = []
    for i, trozo in enumerate(trozos):
        hablante = ""
        m = _HABLANTE.match(trozo)
        if m:
            nombre = m.group(1).strip()
            hablante = _GENERICOS.get(nombre, nombre.title())
            trozo = trozo[m.end():]
        trozo = re.sub(r"\s+", " ", trozo).strip(" \"")
        if not re.search(r"\w", trozo):
            continue
        turnos.append(
            Turno(
                _oraciones(sin_mayusculas_sostenidas(trozo)),
                hablante,
                con_guion and i > 0,
            )
        )
    return turnos


def unir(turnos: list[Turno], traducidas: list[list[str]]) -> str:
    """Rearma el subtitulo con las oraciones ya traducidas."""
    renglones = []
    for turno, oraciones in zip(turnos, traducidas):
        linea = " ".join(o for o in oraciones if o)
        if not linea:
            continue
        if turno.hablante:
            linea = f"{turno.hablante}: {linea}"
        # El guion solo aporta cuando hay mas de un turno en pantalla.
        renglones.append(f"– {linea}" if turno.guion and len(turnos) > 1 else linea)
    return "\n".join(renglones)

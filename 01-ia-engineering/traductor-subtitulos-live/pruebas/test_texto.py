"""Pruebas sin modelos: python -m unittest discover pruebas"""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from seguimiento import CORRIGE, FIN, NUEVA, DetectorCambio, Seguimiento  # noqa: E402
from texto import separar, sin_mayusculas_sostenidas, unir  # noqa: E402


def oraciones(texto):
    return [t.oraciones for t in separar(texto)]


class Texto(unittest.TestCase):
    def test_mayusculas_sostenidas(self):
        self.assertEqual(
            sin_mayusculas_sostenidas("GET DOWN! I SAID NOW."), "Get down! I said now."
        )
        self.assertEqual(sin_mayusculas_sostenidas("The FBI called."), "The FBI called.")

    def test_dialogo_en_dos_turnos(self):
        for texto in (
            "- Who's there?\n- It's me.",
            "-Who's there? -It's me.",
            "-Who's there?\nIt's me.",  # el OCR perdio el segundo guion
        ):
            self.assertEqual(oraciones(texto), [["Who's there?"], ["It's me."]], texto)

    def test_guion_dentro_de_palabra_no_separa(self):
        self.assertEqual(oraciones("A well-known man."), [["A well-known man."]])

    def test_renglones_de_una_oracion_se_unen(self):
        self.assertEqual(
            oraciones("I thought I could fix it,\nbut I didn't."),
            [["I thought I could fix it, but I didn't."]],
        )

    def test_sonidos_y_musica_se_omiten(self):
        for texto in ("[thunder rumbling]", "♪ soft music ♪", "(sighs)"):
            self.assertEqual(separar(texto), [], texto)
        self.assertEqual(oraciones("(sighs) I'm tired."), [["I'm tired."]])

    def test_abreviaturas(self):
        self.assertEqual(oraciones("Mr. Smith left. He ran."), [["Mr. Smith left.", "He ran."]])

    def test_hablante(self):
        turnos = separar("WOMAN: Help me!")
        self.assertEqual(unir(turnos, [["¡Ayúdame!"]]), "Mujer: ¡Ayúdame!")


class Sigue(unittest.TestCase):
    def eventos(self, *lecturas):
        s = Seguimiento()
        return [e[0] if e else None for e in map(s.procesar, lecturas)]

    def test_no_repite(self):
        self.assertEqual(self.eventos("Hello there", "Hello there"), [NUEVA, None])

    def test_una_lectura_fallida_no_repite(self):
        self.assertEqual(
            self.eventos("Hello there", "", "Hello there"), [NUEVA, None, None]
        )

    def test_lectura_mas_completa_corrige(self):
        self.assertEqual(self.eventos("ello there", "Hello there"), [NUEVA, CORRIGE])

    def test_fin(self):
        self.assertEqual(self.eventos("Hello", "", ""), [NUEVA, None, FIN])

    def test_subtitulos_que_suben(self):
        s = Seguimiento()
        s.procesar("The first line here\nand the second one")
        self.assertEqual(
            s.procesar("and the second one\nwith something new"),
            (NUEVA, "with something new"),
        )


class Cambio(unittest.TestCase):
    def test_fondo_se_mueve_y_letras_no(self):
        rng = np.random.default_rng(0)
        a, b = (rng.integers(0, 90, (60, 300, 3), np.uint8) for _ in range(2))
        for f in (a, b):
            f[20:40, 50:250:4] = 255
        d = DetectorCambio()
        d.recordar(a, [(50, 20, 250, 40)])
        self.assertTrue(d.sigue_igual(b))
        self.assertFalse(d.sigue_igual(np.zeros_like(a)))


if __name__ == "__main__":
    unittest.main()

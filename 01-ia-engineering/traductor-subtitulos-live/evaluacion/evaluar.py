"""Mide lectura, traduccion y seguimiento con subtitulos simulados.

Dibuja las frases de frases.json sobre fotos reales en movimiento, con el tamano
de una zona chica (664x117), varios estilos de letra y compresion de video.
Requiere: pip install sacrebleu pillow

    python evaluacion/evaluar.py --fondos carpeta_con_fotos
    python evaluacion/evaluar.py --fondos carpeta --grupo ajuste --detalle
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from sacrebleu.metrics import CHRF

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))

from ocr import LectorSubtitulos  # noqa: E402
from seguimiento import DetectorCambio, Seguimiento  # noqa: E402
from traductor import TraductorOffline  # noqa: E402

ANCHO, ALTO = 664, 117
FUENTES = [
    "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf",
    "C:/Windows/Fonts/verdanab.ttf", "C:/Windows/Fonts/segoeui.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf",
]
ESTILOS = ["contorno", "contorno", "sombra", "caja"]
_chrf = CHRF(word_order=2)


# ------------------------------------------------------------------ metricas
def _limpio(t: str) -> str:
    t = re.sub(r"(^|\s)[-–]\s*", r"\1-", t.replace("’", "'"))
    return re.sub(r"\s+", " ", t).strip()


def puntaje(salida: str, referencias: list[str]) -> float:
    """chrF++ de 0 a 100 contra la mejor referencia; "" = no debe mostrar nada."""
    if referencias == [""] or not salida.strip():
        return 100.0 if referencias == [""] and not salida.strip() else 0.0
    h = _limpio(salida).lower()
    return max(_chrf.sentence_score(h, [_limpio(r).lower()]).score for r in referencias)


def distancia(a: str, b: str) -> int:
    fila = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        nueva = [i]
        for j, y in enumerate(b, 1):
            nueva.append(min(fila[j] + 1, nueva[-1] + 1, fila[j - 1] + (x != y)))
        fila = nueva
    return fila[-1]


# ------------------------------------------------------------------- imagenes
class Pintor:
    def __init__(self, fondos: Path):
        self.fotos = sorted(p for e in ("*.jpg", "*.png") for p in fondos.rglob(e))
        self.fuentes = [f for f in FUENTES if Path(f).exists()]
        if not self.fotos or not self.fuentes:
            sys.exit("Faltan fotos en --fondos o fuentes instaladas.")

    def fondo(self, r, w, h):
        im = cv2.imdecode(np.fromfile(r.choice(self.fotos), np.uint8), 1)
        e = max(w / im.shape[1], h / im.shape[0]) * r.uniform(1.0, 1.6)
        im = cv2.resize(im, (int(im.shape[1] * e) + 1, int(im.shape[0] * e) + 1))
        x, y = r.randint(0, im.shape[1] - w), r.randint(0, im.shape[0] - h)
        return im[y:y + h, x:x + w].copy()

    def estilo(self, r, texto):
        ruta, px = r.choice(self.fuentes), r.choice([20, 22, 24, 28, 32])
        while True:
            f = ImageFont.truetype(ruta, px)
            if max(f.getlength(t) for t in texto.split("\n")) < ANCHO - 20:
                break
            px -= 1
        color = r.choice([(255, 255, 255)] * 2 + [(255, 236, 90)])
        return f, px, r.choice(ESTILOS), color, r.choice([45, 60, 80])

    @staticmethod
    def pinta(fondo, texto, estilo):
        f, px, tipo, color, _ = estilo
        im = Image.fromarray(fondo[:, :, ::-1]).convert("RGBA")
        capa = Image.new("RGBA", im.size, (0, 0, 0, 0))
        d, alto = ImageDraw.Draw(capa), int(px * 1.22)
        renglones = texto.split("\n")
        y = (im.height - alto * len(renglones)) // 2
        for t in renglones:
            w = d.textlength(t, font=f)
            x = (im.width - w) / 2
            borde = {}
            if tipo == "caja":
                d.rectangle([x - 8, y, x + w + 8, y + alto], fill=(0, 0, 0, 190))
            elif tipo == "sombra":
                d.text((x + 2, y + 2), t, font=f, fill=(0, 0, 0, 220))
            else:
                borde = {"stroke_width": max(1, px // 14), "stroke_fill": (0, 0, 0, 255)}
            d.text((x, y), t, font=f, fill=color + (255,), **borde)
            y += alto
        return np.array(Image.alpha_composite(im, capa).convert("RGB"))[:, :, ::-1].copy()


def comprime(im, calidad):
    return cv2.imdecode(cv2.imencode(".jpg", im, [1, calidad])[1], 1)


def video(frases, pintor, semilla):
    """Capturas a 3 por segundo: (imagen, indice de la frase o -1)."""
    r, capturas = random.Random(semilla), []
    orden = [i for i, x in enumerate(frases) if "♪" not in x["en"]]
    r.shuffle(orden)
    for i in orden:
        texto, dura, hueco = frases[i]["en"], r.choice([4, 5, 6, 8, 10, 12]), r.choice([0, 0, 1, 2, 3])
        estilo, entra_suave = pintor.estilo(r, texto), r.random() < 0.35
        grande, paso = pintor.fondo(r, ANCHO + 90, ALTO + 30), r.choice([4, 5, 6])
        for t in range(dura + hueco):
            x, y = min(t * paso, 88), min(t * 2, 29)
            base = grande[y:y + ALTO, x:x + ANCHO].copy()
            im = base
            if t < dura:
                im = pintor.pinta(base, texto, estilo)
                if entra_suave and t == 0:
                    im = cv2.addWeighted(im, 0.35, base, 0.65, 0)
            capturas.append((comprime(im, estilo[4]), i if t < dura else -1))
    return capturas


# ------------------------------------------------------------------ medicion
def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser()
    p.add_argument("--fondos", type=Path, required=True)
    p.add_argument("--grupo", default="prueba", choices=["ajuste", "prueba"])
    p.add_argument("--semilla", type=int, default=12)
    p.add_argument("--detalle", action="store_true")
    a = p.parse_args()

    frases = json.loads((AQUI / "frases.json").read_text(encoding="utf-8"))[a.grupo]
    pintor, lector, traductor = Pintor(a.fondos), LectorSubtitulos(), TraductorOffline()

    tipos: dict[str, list[float]] = {}
    for x in frases:
        tipos.setdefault(x["tipo"], []).append(puntaje(traductor.traducir(x["en"]), x["es"]))
    todos = [v for t in tipos.values() for v in t]
    print(f"Traducción   chrF++ {np.mean(todos):.1f}", {k: round(np.mean(v)) for k, v in tipos.items()})

    r, errores, letras, exactas, n = random.Random(a.semilla), 0, 0, 0, 0
    for x in [x for x in frases if "♪" not in x["en"]] * 3:
        estilo = pintor.estilo(r, x["en"])
        im = comprime(pintor.pinta(pintor.fondo(r, ANCHO, ALTO), x["en"], estilo), estilo[4])
        leido, real = _limpio(lector.leer(im)), _limpio(x["en"])
        d = distancia(leido, real)
        errores, letras, exactas, n = errores + d, letras + len(real), exactas + (d == 0), n + 1
    print(f"Lectura      error por carácter {errores / letras:.2%} · exactas {exactas}/{n}")

    traductor._cache.clear()
    seguimiento, cambio = Seguimiento(), DetectorCambio()
    mostrado: dict[int, list[tuple[str, str]]] = {}
    tiempos, lecturas, capturas = [], 0, video(frases, pintor, a.semilla)
    for im, i in capturas:
        t0 = time.perf_counter()
        if not cambio.sigue_igual(im):
            lecturas += 1
            texto = lector.leer(im)
            cambio.recordar(im, lector.cajas)
            evento = seguimiento.procesar(texto)
            es = traductor.traducir(evento[1]) if evento and evento[1] else ""
            if es:
                mostrado.setdefault(i, []).append((evento[0], es))
        tiempos.append(time.perf_counter() - t0)
    reales = sorted({i for _, i in capturas if i >= 0})
    repetidas = sum(
        max(0, sum(e == "nueva" for e, _ in v) - 1) for k, v in mostrado.items() if k >= 0
    )
    perdidas = sum(k not in mostrado for k in reales if frases[k]["es"] != [""])
    final = [puntaje(mostrado[k][-1][1] if k in mostrado else "", frases[k]["es"]) for k in reales]
    print(
        f"De inicio a fin  chrF++ {np.mean(final):.1f} · {len(reales)} subtítulos · "
        f"repetidos {repetidas} · perdidos {perdidas} · OCR en {lecturas} de {len(capturas)} "
        f"capturas · {np.mean(tiempos) * 1000:.0f} ms por captura"
    )
    if a.detalle:
        for k in reales:
            print(f"{frases[k]['en']!r} -> {[t for _, t in mostrado.get(k, [])]}")


if __name__ == "__main__":
    main()

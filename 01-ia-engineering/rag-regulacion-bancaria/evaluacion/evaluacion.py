import json
import sys
from pathlib import Path

# El buscador vive en la carpeta backend; se agrega a las rutas donde
# Python busca módulos para poder importarlo desde aquí.
RAIZ = Path(__file__).resolve().parent.parent
sys.path.append(str(RAIZ / "backend"))

from buscador import Buscador  # noqa: E402

PREGUNTAS = Path(__file__).resolve().parent / "preguntas.json"

# Cuántos resultados se revisan por pregunta.
K = 5


def medir(posiciones):
    """Devuelve Recall@K y MRR de una lista de posiciones (None = no apareció)."""
    recall = sum(p is not None for p in posiciones) / len(posiciones)
    mrr = sum(1 / p for p in posiciones if p) / len(posiciones)
    return recall, mrr


def evaluar():
    """
    Corre todas las preguntas de prueba e imprime el resultado.

    Para cada pregunta busca en qué posición aparece el primer artículo
    esperado. Al final imprime Recall@K y MRR por grupo de preguntas:
    "original" y "ajuste" se usaron para decidir; "prueba" solo para medir.
    """
    casos = json.loads(PREGUNTAS.read_text(encoding="utf-8"))
    casos = [c for c in casos if c["articulos"]]
    buscador = Buscador()
    grupos = {}

    for caso in casos:
        resultados = buscador.buscar(caso["pregunta"], k=K)
        encontrados = [r["articulo"] for r in resultados]

        # Posición (empezando en 1) del primer artículo esperado; None si
        # ninguno apareció entre los K resultados.
        posicion = next(
            (i + 1 for i, art in enumerate(encontrados) if art in caso["articulos"]),
            None,
        )
        grupos.setdefault(caso["grupo"], []).append(posicion)
        marca = f"OK   posición {posicion}" if posicion else "FALLA"
        print(f"{marca:15s} esperado {caso['articulos']}  |  {caso['pregunta']}")

    print("-" * 60)
    grupos["total"] = [p for lista in grupos.values() for p in lista]
    for nombre, posiciones in grupos.items():
        recall, mrr = medir(posiciones)
        print(f"{nombre:10s} n={len(posiciones):3d}  Recall@{K}: {recall:.0%}  MRR: {mrr:.2f}")


if __name__ == "__main__":
    evaluar()

"""Descarga (una sola vez) el modelo de traduccion ingles -> espanol.

Es el paquete en->es de Argos Translate (~90 MB). Se guarda en la misma carpeta
que usa Argos, asi que si ya lo tenias instalado no se descarga nada.
"""

from __future__ import annotations

import io
import json
import sys
import urllib.request
import zipfile

from traductor import TraductorOffline, buscar_modelo, carpeta_modelos

INDICE = (
    "https://raw.githubusercontent.com/argosopentech/argospm-index/main/index.json"
)


def _descargar(url: str) -> bytes:
    peticion = urllib.request.Request(url, headers={"User-Agent": "traductor-subtitulos"})
    with urllib.request.urlopen(peticion, timeout=60) as r:
        total, datos = int(r.headers.get("Content-Length") or 0), io.BytesIO()
        while bloque := r.read(1 << 20):
            datos.write(bloque)
            if total > 1 << 20:
                print(f"\r  {datos.tell() / 1e6:.0f} de {total / 1e6:.0f} MB", end="")
        print()
        return datos.getvalue()


def instalar(indice: str = INDICE) -> None:
    paquetes = json.loads(_descargar(indice))
    elegido = next(
        p for p in paquetes if p["from_code"] == "en" and p["to_code"] == "es"
    )
    url = next(u for u in elegido["links"] if u.startswith("http"))
    print("Descargando el modelo, solo esta vez...")
    destino = carpeta_modelos()
    destino.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(_descargar(url))) as z:
        z.extractall(destino)


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass
    try:
        print("El modelo ya está instalado en:", buscar_modelo())
    except FileNotFoundError:
        instalar()
    print("Prueba:", TraductorOffline().traducir("HELLO, HOW ARE YOU?"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

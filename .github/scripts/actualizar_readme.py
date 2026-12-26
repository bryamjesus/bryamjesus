"""Pone al día el README del perfil con datos reales de GitHub.

Solo toca lo que está entre las marcas <!-- nombre --> y <!-- /nombre -->.
Si algo no se puede leer, falla y deja el README como estaba.
"""

import json
import os
import re
import urllib.request
from pathlib import Path

USUARIO = "bryam-talledo"
README = Path("README.md")


def pedir(ruta):
    peticion = urllib.request.Request(f"https://api.github.com/{ruta}")
    peticion.add_header("Accept", "application/vnd.github+json")
    if token := os.environ.get("GITHUB_TOKEN"):
        peticion.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(peticion, timeout=30) as respuesta:
        return json.load(respuesta)


def contar_herramientas(carpetas):
    """Cada herramienta de Makits es una carpeta de src/tools."""
    total = sum(c["type"] == "dir" for c in carpetas)
    if total == 0:
        raise ValueError("No se encontraron herramientas en Makits")
    return str(total)


def reemplazar(texto, nombre, valor):
    patron = re.compile(rf"(<!-- {nombre} -->).*?(<!-- /{nombre} -->)", re.S)
    nuevo, veces = patron.subn(lambda m: m[1] + valor + m[2], texto)
    if veces != 1:
        raise ValueError(f"Falta la marca «{nombre}» en el README")
    return nuevo


if __name__ == "__main__":
    texto = README.read_text(encoding="utf-8")
    texto = reemplazar(texto, "herramientas", contar_herramientas(pedir(f"repos/{USUARIO}/makits/contents/src/tools")))
    README.write_text(texto, encoding="utf-8")

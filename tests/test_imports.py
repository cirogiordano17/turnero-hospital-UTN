"""Importa todos los módulos de la aplicación.

Falla si algún archivo importa algo que ya no existe (por ejemplo, código
borrado) o tiene un error al cargarse. No abre ventanas ni usa la base:
solo carga los módulos.

También falla si algún .py del repo importa una biblioteca que la app ya
no usa (tkcalendar, sv_ttk). Lo revisa leyendo el código con `ast`, sin
importarlo.
"""
import ast
import importlib
import pkgutil
from pathlib import Path

import pytest

PAQUETES = ["entities", "control", "boundary", "frontend", "reports"]


def _modulos() -> list[str]:
    nombres = []
    for paquete in PAQUETES:
        modulo = importlib.import_module(paquete)
        nombres.append(paquete)
        nombres += [m.name for m in pkgutil.walk_packages(modulo.__path__, paquete + ".")]
    return nombres


@pytest.mark.parametrize("nombre", _modulos())
def test_el_modulo_se_importa(nombre):
    importlib.import_module(nombre)


# Bibliotecas que la app dejó de usar en la spec 001: ttkbootstrap reemplaza
# al tema sv-ttk y al selector de fecha de tkcalendar (ADR-002).
BIBLIOTECAS_RETIRADAS = {"tkcalendar", "sv_ttk"}

# Carpetas que no son código de la app (entornos virtuales, git).
_CARPETAS_IGNORADAS = {".git", "venv", ".venv", "ENV", "__pycache__"}


def _archivos_py_del_repo():
    raiz = Path(__file__).resolve().parent.parent
    for ruta in sorted(raiz.rglob("*.py")):
        if not _CARPETAS_IGNORADAS & set(ruta.relative_to(raiz).parts):
            yield raiz, ruta


def _importa_biblioteca_retirada(codigo):
    """Devuelve los nombres de BIBLIOTECAS_RETIRADAS que `codigo` importa."""
    encontradas = set()
    for nodo in ast.walk(ast.parse(codigo)):
        if isinstance(nodo, ast.Import):
            nombres = [alias.name for alias in nodo.names]
        elif isinstance(nodo, ast.ImportFrom) and nodo.module:
            nombres = [nodo.module]
        else:
            continue
        encontradas |= {n.split(".")[0] for n in nombres} & BIBLIOTECAS_RETIRADAS
    return encontradas


def test_ningun_archivo_importa_bibliotecas_retiradas():
    """RF-20 y ADR-002: ningún .py del repo importa tkcalendar ni sv_ttk."""
    problemas = []
    for raiz, ruta in _archivos_py_del_repo():
        # "utf-8-sig" ignora la marca de inicio que algunos editores de
        # Windows dejan al principio del archivo (si no, `ast` no lo lee).
        encontradas = _importa_biblioteca_retirada(ruta.read_text(encoding="utf-8-sig"))
        if encontradas:
            problemas.append(f"{ruta.relative_to(raiz).as_posix()}: {sorted(encontradas)}")
    assert not problemas, "\n".join(problemas)

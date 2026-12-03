"""Importa todos los módulos de la aplicación.

Falla si algún archivo importa algo que ya no existe (por ejemplo, código
borrado) o tiene un error al cargarse. No abre ventanas ni usa la base:
solo carga los módulos.
"""
import importlib
import pkgutil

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

"""Verifica que data/sql/create.sql cree todas las tablas que usan los DAOs.

No necesita base de datos: lee los archivos como texto. Si un DAO empieza a
usar una tabla nueva y nadie la agrega al esquema, este test falla.
"""
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ESQUEMA = RAIZ / "data" / "sql" / "create.sql"
CARPETA_DAOS = RAIZ / "boundary" / "persistence"

# Palabra SQL seguida del nombre de una tabla, por ejemplo "FROM Turno" o "JOIN medico".
_TABLA_EN_SQL = re.compile(r"\b(?:FROM|JOIN|INTO|UPDATE)\s+([A-Za-z_]+)", re.IGNORECASE)
_CREATE = re.compile(r"CREATE\s+(?:TABLE|VIEW)\s+([A-Za-z_]+)", re.IGNORECASE)


def _sin_imports(texto: str) -> str:
    """Quita las líneas de import, para que "from typing import ..." no cuente como tabla."""
    return "\n".join(linea for linea in texto.splitlines()
                     if not re.match(r"\s*(from|import)\s", linea))


def tablas_usadas_por_daos() -> set[str]:
    tablas = set()
    for archivo in CARPETA_DAOS.glob("*_dao.py"):
        sql = _sin_imports(archivo.read_text(encoding="utf-8"))
        tablas |= {nombre.lower() for nombre in _TABLA_EN_SQL.findall(sql)}
    return tablas


def tablas_del_esquema(texto: str) -> set[str]:
    return {nombre.lower() for nombre in _CREATE.findall(texto)}


def test_los_daos_usan_tablas():
    # Si esto falla, cambió la forma de escribir el SQL y el test dejó de detectar tablas.
    assert {"turno", "paciente", "medico"} <= tablas_usadas_por_daos()


def test_el_esquema_crea_todas_las_tablas_de_los_daos():
    faltantes = tablas_usadas_por_daos() - tablas_del_esquema(ESQUEMA.read_text(encoding="utf-8"))
    assert not faltantes, f"Tablas usadas por los DAOs que create.sql no crea: {sorted(faltantes)}"

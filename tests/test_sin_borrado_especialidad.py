"""Las especialidades se dan de baja y nunca se borran (spec 002, RF-29 y RF-30),
y las pantallas no las consultan directamente en la base (RNF-3).

No necesita base de datos: lee el código y los scripts SQL como texto.
"""
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ESQUEMA = RAIZ / "data" / "sql" / "create.sql"
MIGRACION = RAIZ / "data" / "sql" / "migrations" / "001_especialidad_activo.sql"

# Carpetas que no son código del proyecto.
_CARPETAS_IGNORADAS = {".git", ".venv", "venv", "__pycache__", ".pytest_cache"}

# Borrado sobre la tabla de especialidades, con o sin comillas invertidas.
# "Medico_Especialidad" no cuenta: antes del nombre tiene que haber un espacio.
_BORRADO_ESPECIALIDAD = re.compile(r"DELETE\s+FROM\s+`?especialidad\b", re.IGNORECASE)

# Consulta con la tabla de especialidades como tabla principal. Los JOIN que
# quedan en las pantallas (spec 004) no cuentan.
_CONSULTA_ESPECIALIDAD = re.compile(r"\b(FROM|INTO|UPDATE)\s+`?especialidad\b", re.IGNORECASE)


def _archivos_py() -> list[Path]:
    return [archivo for archivo in RAIZ.rglob("*.py")
            if not _CARPETAS_IGNORADAS & set(archivo.relative_to(RAIZ).parts)]


def _tabla_especialidad(texto: str) -> str:
    """Devuelve el bloque CREATE TABLE de la tabla especialidad."""
    coincidencia = re.search(r"CREATE\s+TABLE\s+`?especialidad`?\s*\((.*?)\)\s*ENGINE",
                             texto, re.IGNORECASE | re.DOTALL)
    assert coincidencia, "create.sql no crea la tabla especialidad"
    return coincidencia.group(1)


def test_ningun_py_borra_especialidades():
    # Si esto falla, el test dejó de encontrar el código (por ejemplo, cambió la carpeta).
    archivos = _archivos_py()
    assert any(a.name == "especialidad_dao.py" for a in archivos)

    con_borrado = [str(a.relative_to(RAIZ)) for a in archivos
                   if _BORRADO_ESPECIALIDAD.search(a.read_text(encoding="utf-8"))]
    assert con_borrado == []


def test_create_sql_tiene_activo_en_especialidad():
    tabla = _tabla_especialidad(ESQUEMA.read_text(encoding="utf-8"))
    assert re.search(r"^\s*activo\s+TINYINT", tabla, re.IGNORECASE | re.MULTILINE)


def test_migracion_agrega_activo():
    texto = MIGRACION.read_text(encoding="utf-8")
    assert texto.startswith("SET NAMES utf8mb4;")
    assert re.search(r"ALTER\s+TABLE\s+especialidad\s+ADD\s+COLUMN\s+activo\b",
                     texto, re.IGNORECASE)


def test_pantallas_sin_consultas_de_especialidad():
    """RNF-3: ningún archivo de frontend/ consulta ni modifica Especialidad directamente."""
    archivos = [a for a in _archivos_py() if a.relative_to(RAIZ).parts[0] == "frontend"]
    # Si esto falla, el test dejó de encontrar las pantallas.
    assert any(a.name == "medicos_view.py" for a in archivos)

    con_consulta = [str(a.relative_to(RAIZ)) for a in archivos
                    if _CONSULTA_ESPECIALIDAD.search(a.read_text(encoding="utf-8"))]
    assert con_consulta == []

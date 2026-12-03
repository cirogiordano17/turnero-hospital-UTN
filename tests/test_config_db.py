"""La configuración de la base sale de un solo lugar: config_db() (el .env).

Estos tests no se conectan a MySQL: solo revisan de dónde salen los datos.
"""
import re
from pathlib import Path

from boundary.persistence.database import config_db
from data.database import Database as DatabaseVieja

RAIZ = Path(__file__).resolve().parent.parent


def _entorno_de_prueba(monkeypatch):
    monkeypatch.setenv("DB_HOST", "otro-host")
    monkeypatch.setenv("DB_PORT", "3307")
    monkeypatch.setenv("DB_USER", "usuario")
    monkeypatch.setenv("DB_PASSWORD", "secreto")
    monkeypatch.setenv("DB_NAME", "otra_base")


def test_config_db_lee_las_variables_de_entorno(monkeypatch):
    _entorno_de_prueba(monkeypatch)
    assert config_db() == {
        "host": "otro-host", "port": 3307, "user": "usuario",
        "password": "secreto", "database": "otra_base",
    }


def test_config_db_usa_valores_por_defecto_sin_variables(monkeypatch):
    for nombre in ("DB_HOST", "DB_PORT", "DB_USER", "DB_PASSWORD", "DB_NAME"):
        monkeypatch.delenv(nombre, raising=False)
    assert config_db()["port"] == 3306
    assert config_db()["database"] == "hospital_db"


def test_la_conexion_vieja_usa_la_misma_configuracion(monkeypatch):
    _entorno_de_prueba(monkeypatch)
    db = DatabaseVieja()
    assert (db.host, db.port, db.user, db.password, db.database) == (
        "otro-host", 3307, "usuario", "secreto", "otra_base")


def test_no_hay_host_y_puerto_escritos_en_el_codigo():
    patron = re.compile(r"\d{1,3}(\.\d{1,3}){3}:\d+")  # por ejemplo 127.0.0.1:3306
    encontrados = [
        f"{archivo.relative_to(RAIZ)}:{numero}"
        for carpeta in ("frontend", "data", "control", "boundary")
        for archivo in (RAIZ / carpeta).rglob("*.py")
        for numero, linea in enumerate(archivo.read_text(encoding="utf-8").splitlines(), 1)
        if patron.search(linea)
    ]
    assert not encontrados, f"Host y puerto escritos a mano en: {encontrados}"

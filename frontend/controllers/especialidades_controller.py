"""Boundary (UI) — Adaptador delgado entre la vista de Especialidades y GestorEspecialidad.

Las reglas (IDs y nombres repetidos, baja solo sin médicos activos) están
en el gestor; acá solo se convierten los datos de la pantalla y se pasan
los errores a texto, porque la pantalla espera (ok, mensaje).
"""
from __future__ import annotations
import logging

from boundary.persistence.database import Database
from boundary.persistence.especialidad_dao import EspecialidadDAO
from control.gestor_especialidad import GestorEspecialidad
from entities.exceptions import EntidadNoEncontradaError, DuplicadoError, ValidacionError

logger = logging.getLogger(__name__)

# Errores de negocio cuyo texto ya está escrito para mostrarse tal cual.
_ERRORES_DE_NEGOCIO = (DuplicadoError, ValidacionError, EntidadNoEncontradaError)


def _build_gestor() -> GestorEspecialidad:
    return GestorEspecialidad(EspecialidadDAO(Database()))


class EspecialidadesController:
    """Boundary (UI) — Delega en GestorEspecialidad. Sin lógica de negocio."""

    def __init__(self) -> None:
        self._gestor = _build_gestor()

    def crear(self, id_especialidad, nombre, descripcion) -> tuple[bool, str]:
        """Crea una especialidad con el ID cargado a mano."""
        if not id_especialidad or not nombre or not descripcion:
            return False, "Faltan datos obligatorios"
        try:
            id_int = int(id_especialidad)
        except ValueError:
            return False, "El ID debe ser un número"
        return self._hacer(lambda: self._gestor.crear_especialidad(id_int, nombre, descripcion),
                           "Especialidad creada exitosamente")

    def modificar(self, id_especialidad, nombre, descripcion) -> tuple[bool, str]:
        """Cambia nombre y descripción de una especialidad activa."""
        return self._hacer(
            lambda: self._gestor.modificar_especialidad(int(id_especialidad), nombre, descripcion),
            "Especialidad modificada exitosamente")

    def dar_de_baja(self, id_especialidad) -> tuple[bool, str]:
        """Marca la especialidad como inactiva; no la borra de la base."""
        return self._hacer(lambda: self._gestor.dar_de_baja(int(id_especialidad)),
                           "Especialidad dada de baja")

    def listar(self) -> list[dict]:
        """Especialidades activas, con las claves que usa la tabla."""
        try:
            filas = self._gestor.listar_activas()
        except Exception as e:
            # Como antes: si la base falla, la tabla queda vacía en lugar de romper la pantalla.
            logger.error("Error al listar especialidades: %s", e)
            return []
        return [{"id": f["id_especialidad"], "nombre": f["nombre"],
                 "descripcion": f["descripcion"]} for f in filas]

    @staticmethod
    def _hacer(accion, texto_exito: str) -> tuple[bool, str]:
        """Corre la acción del gestor y devuelve (ok, mensaje) para la pantalla."""
        try:
            accion()
            return True, texto_exito
        except (*_ERRORES_DE_NEGOCIO, RuntimeError) as e:
            # RuntimeError trae el texto de una falla de la base ("No se pudo ...").
            return False, str(e)
        except Exception as e:
            return False, f"Error: {e}"

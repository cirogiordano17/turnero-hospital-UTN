"""Control — Casos de uso de gestión de especialidades.

Las especialidades no se borran: se dan de baja (principio 9 de la
constitución). Una dada de baja sigue ocupando su ID y su nombre, así que
no se puede crear otra con ellos.
"""
from __future__ import annotations

from boundary.persistence.especialidad_dao import EspecialidadDAO
from entities.especialidad import Especialidad
from entities.exceptions import (
    EntidadNoEncontradaError, DuplicadoError, ValidacionError,
)


class GestorEspecialidad:
    """Rol ECB: Control."""

    def __init__(self, especialidad_dao: EspecialidadDAO) -> None:
        self._especialidad_dao = especialidad_dao

    def crear_especialidad(self, id_especialidad: int, nombre: str,
                           descripcion: str = "") -> Especialidad:
        """Da de alta una especialidad con el ID cargado a mano.

        Rechaza el ID de otra especialidad (activa o dada de baja) y el
        nombre de una dada de baja. Si el nombre es de una activa, lo
        rechaza la clave única de la base y el DAO no guarda.
        """
        especialidad = Especialidad(id_especialidad, nombre, descripcion)
        existente = self._especialidad_dao.buscar_por_id(id_especialidad)
        if existente and existente["activo"]:
            raise DuplicadoError(f"Ya existe una especialidad con ID {id_especialidad}")
        if existente:
            raise DuplicadoError(
                f"Ya existe una especialidad dada de baja con ID {id_especialidad}")
        self._rechazar_nombre_dado_de_baja(especialidad.nombre, id_especialidad)
        if not self._especialidad_dao.insertar(id_especialidad, especialidad.nombre,
                                               especialidad.descripcion):
            raise RuntimeError("No se pudo crear la especialidad")
        return especialidad

    def modificar_especialidad(self, id_especialidad: int, nombre: str,
                               descripcion: str) -> Especialidad:
        """Cambia nombre y descripción de una especialidad activa."""
        self._buscar_activa(id_especialidad)
        especialidad = Especialidad(id_especialidad, nombre, descripcion)
        self._rechazar_nombre_dado_de_baja(especialidad.nombre, id_especialidad)
        if not self._especialidad_dao.actualizar(id_especialidad, especialidad.nombre,
                                                 especialidad.descripcion):
            raise RuntimeError("No se pudo modificar la especialidad")
        return especialidad

    def dar_de_baja(self, id_especialidad: int) -> None:
        """Marca la especialidad como inactiva si no tiene médicos activos."""
        self._buscar_activa(id_especialidad)
        medicos = self._especialidad_dao.contar_medicos_activos(id_especialidad)
        if medicos > 0:
            raise ValidacionError(
                f"No se puede dar de baja. Hay {medicos} médico(s) activo(s) asignado(s)")
        if not self._especialidad_dao.dar_de_baja(id_especialidad):
            raise RuntimeError("No se pudo dar de baja la especialidad")

    def listar_activas(self) -> list[dict]:
        """Especialidades que no están dadas de baja."""
        return self._especialidad_dao.listar_activas()

    def _buscar_activa(self, id_especialidad: int) -> dict:
        """Devuelve la fila de la especialidad; si no existe o está de baja, avisa."""
        existente = self._especialidad_dao.buscar_por_id(id_especialidad)
        if not existente or not existente["activo"]:
            raise EntidadNoEncontradaError(
                f"No se encontró especialidad con ID {id_especialidad}")
        return existente

    def _rechazar_nombre_dado_de_baja(self, nombre: str, id_especialidad: int) -> None:
        """Avisa si el nombre es de otra especialidad que está dada de baja."""
        mismo_nombre = self._especialidad_dao.buscar_por_nombre(nombre)
        if (mismo_nombre and mismo_nombre["id_especialidad"] != id_especialidad
                and not mismo_nombre["activo"]):
            raise DuplicadoError(
                f"Ya existe una especialidad dada de baja con el nombre '{nombre}'")

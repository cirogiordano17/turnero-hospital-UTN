"""Boundary (Persistencia) — DAO de Especialidad.

Las especialidades no se borran: se dan de baja poniendo activo = 0
(principio 9 de la constitución). Por eso no hay ningún DELETE acá.
"""
from __future__ import annotations
from typing import Optional
from boundary.persistence.database import Database


class EspecialidadDAO:
    """Rol ECB: Boundary (Persistencia)."""

    def __init__(self, db: Database) -> None:
        self._db = db

    def listar_activas(self) -> list[dict]:
        """Especialidades que no están dadas de baja, ordenadas por nombre."""
        with self._db:
            return self._db.obtener_registros(
                "SELECT id_especialidad, nombre, descripcion"
                " FROM Especialidad WHERE activo = 1 ORDER BY nombre"
            )

    def buscar_por_id(self, id_especialidad: int) -> Optional[dict]:
        """Busca por ID, esté activa o dada de baja (trae `activo` para saberlo)."""
        with self._db:
            return self._db.obtener_registro(
                "SELECT id_especialidad, nombre, descripcion, activo"
                " FROM Especialidad WHERE id_especialidad = %s",
                (id_especialidad,),
            )

    def buscar_por_nombre(self, nombre: str) -> Optional[dict]:
        """Busca por nombre, esté activa o dada de baja.

        La comparación la hace la base, con la misma regla de mayúsculas y
        acentos que usa la clave única del nombre.
        """
        with self._db:
            return self._db.obtener_registro(
                "SELECT id_especialidad, nombre, activo"
                " FROM Especialidad WHERE nombre = %s",
                (nombre,),
            )

    def insertar(self, id_especialidad: int, nombre: str, descripcion: str) -> bool:
        """Guarda una especialidad nueva, activa, con el ID cargado a mano."""
        with self._db:
            filas = self._db.ejecutar_consulta(
                "INSERT INTO Especialidad (id_especialidad, nombre, descripcion, activo)"
                " VALUES (%s, %s, %s, 1)",
                (id_especialidad, nombre, descripcion),
            )
            return bool(filas and filas > 0)

    def actualizar(self, id_especialidad: int, nombre: str, descripcion: str) -> bool:
        with self._db:
            filas = self._db.ejecutar_consulta(
                "UPDATE Especialidad SET nombre=%s, descripcion=%s"
                " WHERE id_especialidad=%s",
                (nombre, descripcion, id_especialidad),
            )
            return bool(filas and filas > 0)

    def contar_medicos_activos(self, id_especialidad: int) -> int:
        """Cuántos médicos activos tienen asignada la especialidad.

        Los médicos dados de baja no cuentan.
        """
        with self._db:
            fila = self._db.obtener_registro(
                "SELECT COUNT(*) AS total FROM Medico_Especialidad me"
                " JOIN Medico m ON m.matricula = me.matricula"
                " WHERE me.id_especialidad = %s AND m.activo = 1",
                (id_especialidad,),
            )
            return int(fila["total"]) if fila else 0

    def dar_de_baja(self, id_especialidad: int) -> bool:
        """Marca la especialidad como inactiva; el registro sigue en la base.

        Devuelve False si no cambió ninguna fila (no existe o ya estaba de baja).
        """
        with self._db:
            filas = self._db.ejecutar_consulta(
                "UPDATE Especialidad SET activo = 0"
                " WHERE id_especialidad = %s AND activo = 1",
                (id_especialidad,),
            )
            return bool(filas and filas > 0)

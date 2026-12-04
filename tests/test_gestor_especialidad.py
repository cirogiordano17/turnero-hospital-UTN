"""Tests de las reglas de alta, modificación y baja de especialidades.

El DAO se reemplaza con un objeto falso, así que no hace falta la base.
"""
import unittest
from unittest.mock import MagicMock

from control.gestor_especialidad import GestorEspecialidad
from boundary.persistence.especialidad_dao import EspecialidadDAO
from entities.exceptions import (
    DuplicadoError, EntidadNoEncontradaError, ValidacionError,
)


def _fila(id_especialidad=1, nombre="Cardiología", activo=1, descripcion=""):
    """Arma una fila como la que devuelve el DAO."""
    return dict(id_especialidad=id_especialidad, nombre=nombre,
                descripcion=descripcion, activo=activo)


class _ConDaoFalso(unittest.TestCase):

    def setUp(self):
        self.dao = MagicMock(spec=EspecialidadDAO)
        self.dao.buscar_por_id.return_value = None
        self.dao.buscar_por_nombre.return_value = None
        self.gestor = GestorEspecialidad(self.dao)


class TestCrearEspecialidad(_ConDaoFalso):

    def test_id_de_una_activa_lanza_duplicado(self):
        self.dao.buscar_por_id.return_value = _fila(id_especialidad=5)

        with self.assertRaises(DuplicadoError) as error:
            self.gestor.crear_especialidad(5, "Neurología", "")

        self.assertEqual(str(error.exception), "Ya existe una especialidad con ID 5")
        self.dao.insertar.assert_not_called()

    def test_id_de_una_dada_de_baja_lanza_duplicado(self):
        self.dao.buscar_por_id.return_value = _fila(id_especialidad=5, activo=0)

        with self.assertRaises(DuplicadoError) as error:
            self.gestor.crear_especialidad(5, "Neurología", "")

        self.assertEqual(str(error.exception),
                         "Ya existe una especialidad dada de baja con ID 5")
        self.dao.insertar.assert_not_called()

    def test_nombre_de_una_dada_de_baja_lanza_duplicado(self):
        self.dao.buscar_por_nombre.return_value = _fila(
            id_especialidad=3, nombre="Neurología", activo=0)

        with self.assertRaises(DuplicadoError) as error:
            self.gestor.crear_especialidad(9, "Neurología", "")

        self.assertEqual(str(error.exception),
                         "Ya existe una especialidad dada de baja con el nombre 'Neurología'")
        self.dao.insertar.assert_not_called()

    def test_alta_correcta_guarda_con_el_id_cargado(self):
        self.dao.insertar.return_value = True

        especialidad = self.gestor.crear_especialidad(9, "  Neurología ", "Sistema nervioso")

        self.dao.insertar.assert_called_once_with(9, "Neurología", "Sistema nervioso")
        self.assertEqual(especialidad.id_especialidad, 9)
        self.assertEqual(especialidad.nombre, "Neurología")

    def test_si_el_dao_no_guarda_lanza_runtime(self):
        self.dao.insertar.return_value = False

        with self.assertRaises(RuntimeError) as error:
            self.gestor.crear_especialidad(9, "Neurología", "")

        self.assertEqual(str(error.exception), "No se pudo crear la especialidad")

    def test_nombre_vacio_lanza_validacion(self):
        with self.assertRaises(ValidacionError):
            self.gestor.crear_especialidad(9, "  ", "")

        self.dao.insertar.assert_not_called()


class TestModificarEspecialidad(_ConDaoFalso):

    def test_nombre_de_otra_dada_de_baja_lanza_duplicado(self):
        self.dao.buscar_por_id.return_value = _fila(id_especialidad=1)
        self.dao.buscar_por_nombre.return_value = _fila(
            id_especialidad=3, nombre="Neurología", activo=0)

        with self.assertRaises(DuplicadoError) as error:
            self.gestor.modificar_especialidad(1, "Neurología", "")

        self.assertEqual(str(error.exception),
                         "Ya existe una especialidad dada de baja con el nombre 'Neurología'")
        self.dao.actualizar.assert_not_called()

    def test_con_su_propio_nombre_guarda(self):
        self.dao.buscar_por_id.return_value = _fila(id_especialidad=1)
        self.dao.buscar_por_nombre.return_value = _fila(id_especialidad=1)
        self.dao.actualizar.return_value = True

        self.gestor.modificar_especialidad(1, "Cardiología", "Corazón")

        self.dao.actualizar.assert_called_once_with(1, "Cardiología", "Corazón")

    def test_inexistente_lanza_no_encontrada(self):
        with self.assertRaises(EntidadNoEncontradaError) as error:
            self.gestor.modificar_especialidad(7, "Cardiología", "")

        self.assertEqual(str(error.exception), "No se encontró especialidad con ID 7")
        self.dao.actualizar.assert_not_called()

    def test_dada_de_baja_lanza_no_encontrada(self):
        self.dao.buscar_por_id.return_value = _fila(id_especialidad=7, activo=0)

        with self.assertRaises(EntidadNoEncontradaError):
            self.gestor.modificar_especialidad(7, "Cardiología", "")

        self.dao.actualizar.assert_not_called()

    def test_si_el_dao_no_cambia_filas_lanza_runtime(self):
        self.dao.buscar_por_id.return_value = _fila(id_especialidad=1)
        self.dao.actualizar.return_value = False

        with self.assertRaises(RuntimeError) as error:
            self.gestor.modificar_especialidad(1, "Cardiología", "")

        self.assertEqual(str(error.exception), "No se pudo modificar la especialidad")


class TestDarDeBajaEspecialidad(_ConDaoFalso):

    def test_con_medicos_activos_lanza_validacion(self):
        self.dao.buscar_por_id.return_value = _fila(id_especialidad=1)
        self.dao.contar_medicos_activos.return_value = 2

        with self.assertRaises(ValidacionError) as error:
            self.gestor.dar_de_baja(1)

        self.assertEqual(str(error.exception),
                         "No se puede dar de baja. Hay 2 médico(s) activo(s) asignado(s)")
        self.dao.dar_de_baja.assert_not_called()

    def test_sin_medicos_activos_da_de_baja(self):
        self.dao.buscar_por_id.return_value = _fila(id_especialidad=1)
        self.dao.contar_medicos_activos.return_value = 0
        self.dao.dar_de_baja.return_value = True

        self.gestor.dar_de_baja(1)

        self.dao.dar_de_baja.assert_called_once_with(1)

    def test_inexistente_o_dada_de_baja_lanza_no_encontrada(self):
        for fila in (None, _fila(id_especialidad=4, activo=0)):
            self.dao.buscar_por_id.return_value = fila
            with self.assertRaises(EntidadNoEncontradaError):
                self.gestor.dar_de_baja(4)

        self.dao.dar_de_baja.assert_not_called()

    def test_si_el_dao_no_cambia_filas_lanza_runtime(self):
        self.dao.buscar_por_id.return_value = _fila(id_especialidad=1)
        self.dao.contar_medicos_activos.return_value = 0
        self.dao.dar_de_baja.return_value = False

        with self.assertRaises(RuntimeError) as error:
            self.gestor.dar_de_baja(1)

        self.assertEqual(str(error.exception), "No se pudo dar de baja la especialidad")


class TestListarYSinBorrado(_ConDaoFalso):

    def test_listar_activas_delega_en_el_dao(self):
        self.dao.listar_activas.return_value = [_fila()]

        self.assertEqual(self.gestor.listar_activas(), [_fila()])

    def test_el_dao_no_tiene_forma_de_borrar(self):
        self.assertFalse(hasattr(EspecialidadDAO, "eliminar"))
        self.assertFalse(hasattr(GestorEspecialidad, "eliminar_especialidad"))


if __name__ == "__main__":
    unittest.main()

"""
Tests de `TablaConAcciones` (spec 002, diseño 1 del plan).

Usan una tabla y acciones falsas, sin base, dentro de la ventana raíz oculta
de `conftest.py`. Si no hay pantalla, se saltean.

Con la ventana oculta Tk no le da el foco a nadie y las teclas no llegan a
la tabla: los tests de teclado y de foco la muestran mientras corren
(`visible`, de `conftest.py`).
"""
import sys
from tkinter import ttk

import pytest

from frontend.widgets.tabla_acciones import Accion, TablaConAcciones

# Códigos de tecla de Windows para Enter y Supr: Tk necesita uno para
# generar la tecla.
CODIGO_ENTER = 13
CODIGO_SUPR = 46

# Cómo le llegan a Tk Enter y Supr del teclado numérico. En Windows llegan
# igual que las del teclado principal ("Return" 13 y "Delete" 46: probado
# apretando las teclas de verdad), y Tk no puede generar "KP_Enter" ni
# "KP_Delete". En otros sistemas llegan con su propio nombre, que la tabla
# también atiende (ver `test_atiende_teclas_del_numerico`).
if sys.platform == "win32":
    ENTER_NUMERICO = ("Return", CODIGO_ENTER)
    SUPR_NUMERICO = ("Delete", CODIGO_SUPR)
else:
    ENTER_NUMERICO = ("KP_Enter", None)
    SUPR_NUMERICO = ("KP_Delete", None)


class _Armado:
    """Una sección de prueba: barra, tabla y tres acciones que anotan sus llamadas."""

    def __init__(self, raiz, cantidad=5, disponible=None):
        self.llamadas = []
        self.marco = ttk.Frame(raiz)
        self.marco.pack(fill="both", expand=True)
        self.barra = ttk.Frame(self.marco)
        self.barra.pack(fill="x")
        self.campo = ttk.Entry(self.marco)  # otro lugar donde puede estar el foco
        self.campo.pack()
        self.tabla = ttk.Treeview(self.marco, columns=("id", "nombre"), show="headings", height=5)
        self.tabla.pack(fill="both", expand=True)
        acciones = [
            Accion("Modificar", self._anotar("Modificar"), estilo="primary", disponible=disponible),
            Accion("Historial", self._anotar("Historial")),
            Accion("Dar de baja", self._anotar("Dar de baja"), estilo="danger"),
        ]
        self.tabla_acciones = TablaConAcciones(self.tabla, self.barra, acciones, principal=0, baja=2)
        self.tabla_acciones.recargar(_filas(range(1, cantidad + 1)))
        raiz.update()

    def _anotar(self, nombre):
        def accion(fila):
            self.llamadas.append((nombre, fila))
            # Como un diálogo de confirmación, la acción se lleva el foco.
            self.campo.focus_force()
            self.campo.update()
        return accion

    @property
    def botones(self):
        return self.tabla_acciones.botones

    def habilitados(self):
        return [not boton.instate(["disabled"]) for boton in self.botones]

    def elegir(self, clave):
        self.tabla.selection_set(str(clave))
        self.tabla.focus(str(clave))
        self.tabla.update()


def _filas(claves):
    return [(clave, (clave, f"Fila {clave}"), ()) for clave in claves]


@pytest.fixture
def armado(raiz):
    creado = _Armado(raiz)
    yield creado
    creado.marco.destroy()


def _tecla(widget, keysym, keycode=None):
    if keycode is None:
        widget.event_generate("<KeyPress>", keysym=keysym)
    else:
        widget.event_generate("<KeyPress>", keysym=keysym, keycode=keycode)
    widget.update()


def _con_foco_en_la_tabla(armado):
    armado.tabla.focus_force()
    armado.tabla.update()
    assert armado.tabla.focus_get() is armado.tabla


# --- Botones y habilitación (RF-1, RF-3, RF-5, RF-7) ---

def test_botones_en_orden_en_la_barra(armado):
    """RF-1: un botón por acción, en la barra y en el orden dado."""
    assert [boton.cget("text") for boton in armado.botones] == ["Modificar", "Historial", "Dar de baja"]
    assert all(boton.master is armado.barra for boton in armado.botones)


def test_estilos_de_los_botones(armado):
    """RF-3: principal, sin rol y destructivo."""
    estilos = [boton.cget("style") or boton.winfo_class() for boton in armado.botones]
    assert estilos == ["primary.TButton", "TButton", "danger.TButton"]


def test_sin_fila_todo_deshabilitado(armado):
    """RF-5: sin fila elegida, todos los botones deshabilitados."""
    assert armado.tabla.selection() == ()
    assert armado.habilitados() == [False, False, False]
    assert armado.tabla_acciones.fila_elegida() is None


def test_al_elegir_se_habilitan(armado):
    """RF-7: al elegir una fila se habilitan los botones disponibles."""
    armado.elegir(2)
    assert armado.habilitados() == [True, True, True]
    assert armado.tabla_acciones.fila_elegida() == ("2", "Fila 2")


def test_no_disponible_deshabilita_solo_esa(raiz):
    """RF-6: si una acción no está disponible para la fila, solo ella queda deshabilitada."""
    creado = _Armado(raiz, disponible=lambda fila: fila[0] != "3")
    try:
        creado.elegir(3)
        assert creado.habilitados() == [False, True, True]
        creado.elegir(4)
        assert creado.habilitados() == [True, True, True]
    finally:
        creado.marco.destroy()


def test_boton_ejecuta_con_la_fila(armado):
    """RF-4: el botón llama a su acción con los valores de la fila elegida."""
    armado.elegir(4)
    armado.botones[1].invoke()
    assert armado.llamadas == [("Historial", ("4", "Fila 4"))]


# --- Una sola fila elegida (RF-8) ---

def test_una_sola_fila(armado):
    """RF-8: la tabla elige de a una fila, también con la operación de Tk para sumar."""
    assert str(armado.tabla.cget("selectmode")) == "browse"
    armado.elegir(1)
    armado.tabla.tk.call("ttk::treeview::SelectOp", armado.tabla, "3", "toggle")
    armado.tabla.tk.call("ttk::treeview::SelectOp", armado.tabla, "4", "extend")
    armado.tabla.update()
    assert armado.tabla.selection() == ("4",)


# --- Teclado (RF-10 a RF-13) ---

def test_flecha_abajo_cambia_fila_y_botones(raiz, visible):
    """RF-10: la flecha cambia la fila elegida y los botones se actualizan."""
    creado = _Armado(raiz, disponible=lambda fila: fila[0] != "3")
    try:
        creado.elegir(2)
        _con_foco_en_la_tabla(creado)
        assert creado.habilitados()[0] is True
        _tecla(creado.tabla, "Down", 40)
        assert creado.tabla.selection() == ("3",)
        assert creado.habilitados() == [False, True, True]
    finally:
        creado.marco.destroy()


@pytest.mark.parametrize("keysym, keycode", [("Return", CODIGO_ENTER), ENTER_NUMERICO], ids=["principal", "numerico"])
def test_enter_ejecuta_la_principal(armado, visible, keysym, keycode):
    """RF-11: Enter (principal y numérico) ejecuta la acción principal."""
    armado.elegir(2)
    _con_foco_en_la_tabla(armado)
    _tecla(armado.tabla, keysym, keycode)
    assert armado.llamadas == [("Modificar", ("2", "Fila 2"))]


@pytest.mark.parametrize("keysym, keycode", [("Delete", CODIGO_SUPR), SUPR_NUMERICO], ids=["principal", "numerico"])
def test_supr_ejecuta_la_baja(armado, visible, keysym, keycode):
    """RF-12: Supr (principal y numérico) ejecuta la acción de baja."""
    armado.elegir(5)
    _con_foco_en_la_tabla(armado)
    _tecla(armado.tabla, keysym, keycode)
    assert armado.llamadas == [("Dar de baja", ("5", "Fila 5"))]


def test_atiende_teclas_del_numerico(armado):
    """RF-11 y RF-12: la tabla atiende también Enter y Supr del numérico con su propio nombre."""
    atadas = armado.tabla.bind()
    for tecla in ("<Key-Return>", "<Key-KP_Enter>", "<Key-Delete>", "<Key-KP_Delete>"):
        assert tecla in atadas


@pytest.mark.parametrize("keysym, keycode", [
    ("Return", CODIGO_ENTER), ENTER_NUMERICO, ("Delete", CODIGO_SUPR), SUPR_NUMERICO,
])
def test_tecla_sin_fila_no_hace_nada(armado, visible, keysym, keycode):
    """RF-13: sin fila elegida, Enter y Supr no hacen nada."""
    _con_foco_en_la_tabla(armado)
    _tecla(armado.tabla, keysym, keycode)
    assert armado.llamadas == []


def test_enter_con_boton_deshabilitado_no_hace_nada(raiz, visible):
    """RF-13: si la acción principal no está disponible para la fila, Enter no hace nada."""
    creado = _Armado(raiz, disponible=lambda fila: False)
    try:
        creado.elegir(1)
        _con_foco_en_la_tabla(creado)
        _tecla(creado.tabla, "Return", CODIGO_ENTER)
        _tecla(creado.tabla, *ENTER_NUMERICO)
        assert creado.llamadas == []
        # La baja sí está disponible: Supr funciona.
        _tecla(creado.tabla, "Delete", CODIGO_SUPR)
        assert [nombre for nombre, _ in creado.llamadas] == ["Dar de baja"]
    finally:
        creado.marco.destroy()


def test_enter_en_otro_campo_no_ejecuta(armado, visible):
    """Casos límite: con el foco fuera de la tabla, Enter y Supr no disparan acciones."""
    armado.elegir(2)
    armado.campo.focus_force()
    armado.campo.update()
    _tecla(armado.campo, "Return", CODIGO_ENTER)
    _tecla(armado.campo, "Delete", CODIGO_SUPR)
    assert armado.llamadas == []


# --- Foco (RF-15) ---

def test_foco_vuelve_a_la_tabla_con_la_tecla(armado, visible):
    """RF-15: después de Supr (y de responder la confirmación), el foco vuelve a la tabla."""
    armado.elegir(2)
    _con_foco_en_la_tabla(armado)
    _tecla(armado.tabla, "Delete", CODIGO_SUPR)
    assert armado.llamadas  # la acción se llevó el foco al campo
    armado.tabla.update()
    assert armado.tabla.focus_get() is armado.tabla
    assert armado.tabla.selection() == ("2",)


def test_foco_vuelve_a_la_tabla_con_el_boton(armado, visible):
    """RF-15: después de la acción del botón, el foco vuelve a la tabla."""
    armado.elegir(3)
    armado.botones[0].focus_force()
    armado.botones[0].invoke()
    armado.tabla.update()
    assert armado.llamadas == [("Modificar", ("3", "Fila 3"))]
    assert armado.tabla.focus_get() is armado.tabla


# --- Recarga (RF-16, RF-17) ---

def test_recargar_conserva_la_fila_y_la_muestra(raiz, visible):
    """RF-16: recargar con la fila en otra posición la deja elegida, con foco de fila y a la vista."""
    creado = _Armado(raiz, cantidad=30)
    try:
        creado.elegir(2)
        _con_foco_en_la_tabla(creado)
        # La fila 2 pasa al final: fuera de las 5 filas visibles si no se desplaza.
        creado.tabla_acciones.recargar(_filas([c for c in range(1, 31) if c != 2] + [2]))
        creado.tabla.update()
        assert creado.tabla.selection() == ("2",)
        assert creado.tabla.focus() == "2"
        assert creado.tabla.index("2") == 29
        assert creado.tabla.bbox("2") != ""
        assert creado.habilitados() == [True, True, True]
        assert creado.tabla.focus_get() is creado.tabla
        assert creado.tabla_acciones.fila_elegida() == ("2", "Fila 2")
    finally:
        creado.marco.destroy()


def test_recargar_sin_la_fila(armado, visible):
    """RF-17: sin la fila, nada elegido, botones deshabilitados y el foco sigue en la tabla."""
    armado.elegir(3)
    _con_foco_en_la_tabla(armado)
    armado.tabla_acciones.recargar(_filas([1, 2, 4, 5]))
    armado.tabla.update()
    assert armado.tabla.selection() == ()
    assert armado.habilitados() == [False, False, False]
    assert armado.tabla.focus_get() is armado.tabla
    # Enter ya no hace nada.
    _tecla(armado.tabla, "Return", CODIGO_ENTER)
    assert armado.llamadas == []


def test_recargar_sin_fila_elegida_no_elige(armado):
    """RF-16: después de recargar (por ejemplo, al crear), ninguna fila nueva queda elegida."""
    armado.tabla_acciones.recargar(_filas(range(1, 8)))
    armado.tabla.update()
    assert armado.tabla.selection() == ()
    assert armado.habilitados() == [False, False, False]


def test_recargar_con_etiquetas(armado):
    """Las filas llegan con su clave como identificador y con sus etiquetas."""
    armado.tabla_acciones.recargar([(7, (7, "Siete"), ("Programado",)), (8, (8, "Ocho"), ())])
    assert armado.tabla.get_children() == ("7", "8")
    assert tuple(armado.tabla.item("7", "tags")) == ("Programado",)
    assert armado.tabla_acciones.fila_elegida() is None
    armado.elegir(8)
    assert armado.tabla_acciones.fila_elegida() == ("8", "Ocho")

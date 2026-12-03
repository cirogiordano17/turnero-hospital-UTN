"""
Tests de la ventana principal y del tema (spec 001).

Los que necesitan pantalla usan una sola ventana raíz por archivo (oculta),
porque cada ventana raíz nueva crea su propio estilo. Si no hay pantalla
(por ejemplo, en un servidor sin escritorio), se saltean.
"""
import tkinter as tk

import pytest

from frontend.styles.paleta import PALETA
from frontend.styles.theme import (
    ETIQUETA_BAJO_MOUSE,
    NOMBRE_TEMA,
    _marcar_fila_bajo_mouse,
    _sacar_fila_bajo_mouse,
    activar_fila_bajo_mouse,
    aplicar_tema,
)


@pytest.fixture(scope="module")
def raiz():
    """Una ventana de ttkbootstrap oculta, compartida por los tests del archivo."""
    import ttkbootstrap as tb

    try:
        ventana = tb.Window()
    except tk.TclError:
        pytest.skip("sin pantalla")
    ventana.withdraw()
    aplicar_tema(ventana)
    yield ventana
    ventana.destroy()


def _misma(color_a, color_b):
    """Compara dos colores sin importar mayúsculas."""
    return str(color_a).lower() == str(color_b).lower()


def test_aplicar_tema_dos_veces(raiz):
    """RF-10: llamar dos veces no falla y el tema activo sigue siendo el propio."""
    import ttkbootstrap as tb

    aplicar_tema(raiz)
    aplicar_tema(raiz)
    estilo = tb.Style()
    assert estilo.theme_use() == NOMBRE_TEMA
    assert estilo.theme_names().count(NOMBRE_TEMA) == 1
    # Los estados de los botones quedan con colores de la paleta.
    for estado in ("hover", "pressed"):
        assert _misma(estilo.lookup("primary.TButton", "background", [estado]),
                      PALETA["barra_lateral"])
        assert _misma(estilo.lookup("danger.TButton", "background", [estado]),
                      PALETA["destructivo"])
    assert _misma(estilo.lookup("primary.TButton", "background"), PALETA["principal"])
    assert _misma(estilo.lookup("danger.TButton", "background"), PALETA["destructivo"])


def test_fila_bajo_mouse(raiz):
    """RF-10: la fila bajo el mouse lleva la etiqueta y la seleccionada no."""
    from ttkbootstrap import Treeview

    tabla = Treeview(raiz, columns=("a",), show="headings")
    try:
        filas = [tabla.insert("", "end", values=(f"fila {i}",)) for i in range(3)]
        activar_fila_bajo_mouse(tabla)
        assert _misma(tabla.tag_configure(ETIQUETA_BAJO_MOUSE, "background"),
                      PALETA["fila_hover"])
        assert tabla.bind("<Motion>")
        assert tabla.bind("<Leave>")

        def marcadas():
            return set(tabla.tag_has(ETIQUETA_BAJO_MOUSE))

        _marcar_fila_bajo_mouse(tabla, filas[0])
        assert marcadas() == {filas[0]}

        _marcar_fila_bajo_mouse(tabla, filas[1])
        assert marcadas() == {filas[1]}

        # La fila seleccionada conserva su color: no recibe la etiqueta.
        tabla.selection_set(filas[2])
        _marcar_fila_bajo_mouse(tabla, filas[2])
        assert marcadas() == set()

        # Fuera de las filas (por ejemplo, en el espacio vacío de la tabla).
        _marcar_fila_bajo_mouse(tabla, filas[0])
        _marcar_fila_bajo_mouse(tabla, "")
        assert marcadas() == set()

        # Al salir el mouse de la tabla se saca la etiqueta.
        _marcar_fila_bajo_mouse(tabla, filas[1])
        _sacar_fila_bajo_mouse(tabla)
        assert marcadas() == set()
    finally:
        tabla.destroy()

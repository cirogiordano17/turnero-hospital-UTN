"""
Configuración compartida para los tests.

Agrega el directorio raíz al sys.path para que los imports
funcionen igual que en producción.
"""
import sys
import os
import tkinter as tk

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture(scope="session")
def raiz():
    """
    Una ventana de ttkbootstrap oculta, con el tema de la app, compartida por
    todos los tests que necesitan pantalla.

    Es una sola para toda la corrida: cada ventana raíz nueva crea su propio
    estilo, y en Windows crear una segunda en el mismo proceso a veces falla
    al cargar los archivos de Tk ("Can't find a usable tk.tcl"). Si no hay
    pantalla (por ejemplo, en un servidor sin escritorio), los tests que la
    piden se saltean.
    """
    import ttkbootstrap as tb

    from frontend.styles.theme import aplicar_tema

    try:
        ventana = tb.Window()
    except tk.TclError:
        pytest.skip("sin pantalla")
    ventana.withdraw()
    aplicar_tema(ventana)
    yield ventana
    ventana.destroy()


@pytest.fixture
def visible(raiz):
    """
    Muestra la ventana raíz durante el test y la vuelve a ocultar al final.

    Con la ventana oculta, Tk no le da el foco a ningún elemento y las teclas
    simuladas no llegan; además, una vez que la ventana tuvo el foco y se
    ocultó, deja de recibirlas hasta que se la vuelve a mostrar.
    """
    raiz.deiconify()
    raiz.update()
    try:
        yield raiz
    finally:
        raiz.withdraw()
        raiz.update()

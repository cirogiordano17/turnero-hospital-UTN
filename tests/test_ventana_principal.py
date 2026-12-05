"""
Tests de la ventana principal y del tema (spec 001).

Los que necesitan pantalla usan la ventana raíz oculta de `conftest.py`,
una sola para todos los tests. Si no hay pantalla (por ejemplo, en un
servidor sin escritorio), se saltean.
"""
import tkinter as tk
from datetime import date
from tkinter import ttk

import pytest

from frontend.main_window import MarcoPrincipal, tamano_minimo, texto_fecha
from frontend.styles.paleta import COLORES_ESTADO_TURNO, PALETA
from frontend.styles.theme import (
    ETIQUETA_BAJO_MOUSE,
    NOMBRE_TEMA,
    _marcar_fila_bajo_mouse,
    _sacar_fila_bajo_mouse,
    activar_colores_por_estado,
    activar_fila_bajo_mouse,
    aplicar_tema,
    escalar,
    etiqueta_estado,
)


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


def test_boton_deshabilitado_con_paleta(raiz):
    """
    RF-10 y RF-12 (spec 001) y RF-3 (spec 002): el botón deshabilitado (base,
    principal y destructivo) usa colores de la paleta, con un par texto/fondo
    de la tabla de contraste, sea cual sea su rol.
    """
    import ttkbootstrap as tb

    aplicar_tema(raiz)
    estilo = tb.Style()
    # Crear un botón de cada estilo, deshabilitado, por si ttkbootstrap arma
    # el estilo recién con el primer botón: los colores tienen que seguir
    # siendo los del tema.
    botones = [
        tb.Button(raiz, text="a", state="disabled"),
        tb.Button(raiz, text="b", bootstyle="primary", state="disabled"),
        tb.Button(raiz, text="c", bootstyle="danger", state="disabled"),
    ]
    try:
        assert botones[2].cget("style") == "danger.TButton"
        for nombre_estilo in ("TButton", "primary.TButton", "danger.TButton"):
            assert _misma(estilo.lookup(nombre_estilo, "foreground", ["disabled"]),
                          PALETA["texto_deshabilitado"])
            for parte in ("background", "darkcolor", "lightcolor"):
                assert _misma(estilo.lookup(nombre_estilo, parte, ["disabled"]),
                              PALETA["fondo"])
            assert _misma(estilo.lookup(nombre_estilo, "bordercolor", ["disabled"]),
                          PALETA["bordes"])
    finally:
        for boton in botones:
            boton.destroy()


def test_boton_base_con_paleta(raiz):
    """
    RF-10 y RF-13: el botón sin rol (Cancelar, Refrescar, Limpiar) usa colores
    de la paleta en reposo, con el mouse encima y presionado, y el indicador
    de foco es el de los elementos sin relleno de color.
    """
    import ttkbootstrap as tb

    aplicar_tema(raiz)
    estilo = tb.Style()
    boton = tb.Button(raiz, text="a")
    try:
        assert _misma(estilo.lookup("TButton", "background"), PALETA["superficie"])
        assert _misma(estilo.lookup("TButton", "foreground"), PALETA["texto"])
        assert _misma(estilo.lookup("TButton", "bordercolor"), PALETA["bordes"])
        assert _misma(estilo.lookup("TButton", "focuscolor"), PALETA["foco"])
        assert _misma(estilo.lookup("TButton", "background", ["hover"]), PALETA["fila_hover"])
        assert _misma(estilo.lookup("TButton", "background", ["pressed"]),
                      PALETA["fila_seleccionada"])
    finally:
        boton.destroy()


@pytest.mark.parametrize("tecla, codigo", [("space", 32), ("Return", 13)], ids=["espacio", "enter"])
def test_tecla_activa_boton_con_foco(raiz, visible, tecla, codigo):
    """Spec 002, RF-14: la barra espaciadora (y Enter, como antes) activa el botón con el foco."""
    aplicar_tema(raiz)
    llamadas = []
    boton = ttk.Button(raiz, text="Probar", command=lambda: llamadas.append(tecla))
    boton.pack()
    try:
        boton.focus_force()
        boton.update()
        assert boton.focus_get() is boton
        boton.event_generate("<KeyPress>", keysym=tecla, keycode=codigo)
        # La activación de Tk muestra el botón presionado un instante y
        # recién después ejecuta la acción: se espera hasta un segundo.
        for _ in range(20):
            boton.update()
            if llamadas:
                break
            boton.after(50)
        assert llamadas == [tecla]
    finally:
        boton.destroy()


def test_foco_en_tabla(raiz):
    """RF-13: la tabla con el foco muestra el borde del color de foco."""
    import ttkbootstrap as tb

    aplicar_tema(raiz)
    estilo = tb.Style()
    assert _misma(estilo.lookup("Treeview", "bordercolor", ["focus"]), PALETA["foco"])
    # Sin el foco, el borde sigue siendo el de siempre.
    assert not _misma(estilo.lookup("Treeview", "bordercolor"), PALETA["foco"])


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


# --- Colores por estado del turno (spec 002, T6) -----------------------------

def test_etiqueta_estado():
    """RF-18 (spec 002): cada estado conocido tiene su etiqueta; uno desconocido, ninguna."""
    assert etiqueta_estado("Programado") == "estado_Programado"
    assert etiqueta_estado("Atendido") == "estado_Atendido"
    assert etiqueta_estado("Cancelado") == "estado_Cancelado"
    assert etiqueta_estado("Inasistencia") == "estado_Inasistencia"
    assert etiqueta_estado("Otro") is None
    assert etiqueta_estado(None) is None


def test_estilo_estados_treeview(raiz):
    """
    RF-18 (spec 002) y RF-13 (spec 001): la tabla con colores por estado usa
    `Estados.Treeview`, que no fija color de texto para la fila elegida (así
    se ve el color del estado), y conserva el borde de foco y la altura de
    fila de las otras tablas. Se revisa después de crear la tabla, por si
    ttkbootstrap rearma el estilo con el primer widget que lo usa.
    """
    import ttkbootstrap as tb

    aplicar_tema(raiz)
    estilo = tb.Style()
    # La vista de Turnos usa la tabla de ttk (no la de ttkbootstrap).
    tabla = ttk.Treeview(raiz, columns=("a",), show="headings")
    try:
        activar_colores_por_estado(tabla)
        raiz.update_idletasks()
        assert tabla.cget("style") == "Estados.Treeview"

        estados_del_texto = [
            str(entrada[0]) for entrada in estilo.map("Estados.Treeview", "foreground")
        ]
        assert not any("selected" in estado for estado in estados_del_texto)
        assert _misma(estilo.lookup("Estados.Treeview", "foreground", ["disabled"]),
                      PALETA["texto_deshabilitado"])

        assert _misma(estilo.lookup("Estados.Treeview", "bordercolor", ["focus"]),
                      PALETA["foco"])
        assert str(estilo.lookup("Estados.Treeview", "rowheight")) == str(
            estilo.lookup("Treeview", "rowheight"))
        assert str(estilo.lookup("Estados.Treeview", "rowheight")) == str(escalar(raiz, 28))
        assert _misma(estilo.lookup("Estados.Treeview", "background", ["selected"]),
                      PALETA["fila_seleccionada"])

        for estado, color in COLORES_ESTADO_TURNO.items():
            assert _misma(tabla.tag_configure(etiqueta_estado(estado), "foreground"), color)
    finally:
        tabla.destroy()


# --- Barra lateral, encabezado y atajos (T5) ---------------------------------

NOMBRES = ["Turnos", "Pacientes", "Médicos", "Especialidades", "Reportes"]


def _secciones_falsas(contador=None):
    """
    Cinco secciones simples (frames vacíos) con los nombres reales, para no
    construir las vistas de verdad ni tocar la base. Si se pasa `contador`
    (un diccionario), cuenta cuántas veces se construye cada sección.
    """
    def fabrica(nombre):
        def construir(padre):
            if contador is not None:
                contador[nombre] = contador.get(nombre, 0) + 1
            return ttk.Frame(padre)
        return construir

    return [(nombre, fabrica(nombre)) for nombre in NOMBRES]


@pytest.fixture
def marco(raiz):
    """Un MarcoPrincipal con secciones falsas, que se destruye al terminar."""
    creado = MarcoPrincipal(raiz, _secciones_falsas(), hoy=lambda: date(2026, 12, 3))
    creado.pack(fill="both", expand=True)
    raiz.update_idletasks()
    yield creado
    creado.destroy()


def _atajo(widget, numero):
    """
    Simula Alt+número con el foco en `widget` y deja que Tk procese el
    evento. Tk entrega las teclas al widget con foco, por eso se lo da antes.
    Se pasa el código de la tecla para que el evento lleve el carácter, como
    una tecla real (sin él, un campo de texto no escribiría nada igual).
    """
    widget.focus_force()
    widget.update()
    widget.event_generate("<Alt-KeyPress>", keysym=str(numero), keycode=ord(str(numero)))
    widget.update()


def test_texto_fecha():
    """RF-7: la fecha del encabezado va en formato dd/mm/aaaa."""
    assert texto_fecha(date(2026, 12, 3)) == "03/12/2026"
    assert texto_fecha(date(2027, 1, 31)) == "31/01/2027"


def test_tamano_minimo():
    """RF-18: el mínimo es 1100×640, o el tamaño de la pantalla si es más chica."""
    assert tamano_minimo(1366, 768) == (1100, 640)
    assert tamano_minimo(1920, 1080) == (1100, 640)
    assert tamano_minimo(1024, 600) == (1024, 600)
    assert tamano_minimo(1024, 768) == (1024, 640)
    assert tamano_minimo(1280, 600) == (1100, 600)


def test_tamano_minimo_con_escala():
    """RF-18 con la escala de Windows al 150 %: el mínimo llega en píxeles reales (1650×960)."""
    assert tamano_minimo(1920, 1080, minimo=(1650, 960)) == (1650, 960)
    # Pantalla más chica que el mínimo escalado: se usa la pantalla.
    assert tamano_minimo(1366, 768, minimo=(1650, 960)) == (1366, 768)


def test_escalar_usa_la_escala_de_la_pantalla(raiz):
    """Las medidas en píxeles crecen con la escala de Windows (1 al 100 %, 1,5 al 150 %)."""
    from ttkbootstrap.utils import scale_size

    assert escalar(raiz, 100) == scale_size(raiz, 100)
    assert escalar(raiz, 100) >= 100
    assert escalar(raiz, (10, 20)) == (scale_size(raiz, 10), scale_size(raiz, 20))


def test_alto_de_fila_escalado(raiz):
    """El alto de fila de las tablas crece con la escala, para que la letra no quede apretada."""
    import ttkbootstrap as tb

    aplicar_tema(raiz)
    assert int(tb.Style().lookup("Treeview", "rowheight")) == escalar(raiz, 28)


def test_orden_y_seccion_inicial(marco):
    """RF-1 y RF-5: los botones salen en orden y arranca en la primera sección."""
    assert [b.cget("text") for b in marco.botones] == NOMBRES
    assert marco.activa == 0
    assert str(marco.botones[0].cget("style")) == "LateralActiva.TButton"
    assert all(str(b.cget("style")) == "Lateral.TButton" for b in marco.botones[1:])


def test_clic_marca_activa(marco):
    """RF-2: al hacer clic en una sección queda activa y las demás inactivas."""
    marco.botones[3].invoke()
    assert marco.activa == 3
    for i, boton in enumerate(marco.botones):
        esperado = "LateralActiva.TButton" if i == 3 else "Lateral.TButton"
        assert str(boton.cget("style")) == esperado


def test_atajos(marco, visible):
    """RF-3: Alt+1 a Alt+5 muestran la sección 1 a 5, igual que un clic."""
    for numero in (2, 5, 3, 1, 4):
        _atajo(marco.vistas[marco.activa], numero)
        assert marco.activa == numero - 1
        assert str(marco.botones[numero - 1].cget("style")) == "LateralActiva.TButton"


def test_atajo_no_escribe(raiz, marco):
    """RF-4: con el foco en un campo de texto, el atajo no escribe nada."""
    # Con la ventana oculta, Tk no le da el foco a nadie y el campo no
    # recibiría ninguna tecla: se la muestra durante este test.
    raiz.deiconify()
    try:
        campo = ttk.Entry(marco.vistas[0])
        campo.pack()
        campo.insert(0, "Gómez")
        campo.focus_force()
        campo.update()
        # Control: la misma tecla sin Alt sí llega al campo y escribe.
        campo.event_generate("<KeyPress>", keysym="7", keycode=ord("7"))
        campo.update()
        assert campo.get() == "Gómez7"

        _atajo(campo, 2)
        assert marco.activa == 1
        assert campo.get() == "Gómez7"
    finally:
        raiz.withdraw()
        raiz.update()


def test_no_reconstruye(raiz):
    """RNF-2 y RF-6: cada sección se construye una sola vez, al abrir."""
    contador = {}
    creado = MarcoPrincipal(raiz, _secciones_falsas(contador), hoy=lambda: date(2026, 12, 3))
    try:
        assert contador == {nombre: 1 for nombre in NOMBRES}
        vistas = list(creado.vistas)
        for i in (1, 2, 0, 4, 3, 0, 0):
            creado.mostrar(i)
        _atajo(creado.vistas[0], 5)
        assert contador == {nombre: 1 for nombre in NOMBRES}
        assert creado.vistas == vistas
    finally:
        creado.destroy()


def test_solo_la_activa_esta_a_la_vista(marco):
    """
    RF-13: solo la sección activa está ubicada en la ventana. Las otras se
    sacan de la grilla (siguen construidas), así Tab no lleva el foco a
    botones de una sección que no se ve.
    """
    for indice in (0, 3, 1, 4):
        marco.mostrar(indice)
        ubicadas = [i for i, vista in enumerate(marco.vistas) if vista.grid_info()]
        assert ubicadas == [indice]


def test_encabezado_y_fecha(raiz):
    """RF-7 y RF-9: el encabezado muestra la sección activa y vuelve a tomar la fecha."""
    fechas = iter([date(2026, 12, 3), date(2026, 12, 4), date(2026, 12, 5)])
    creado = MarcoPrincipal(raiz, _secciones_falsas(), hoy=lambda: next(fechas))
    try:
        assert creado.etiqueta_nombre.cget("text") == "Turnos"
        assert creado.etiqueta_fecha.cget("text") == "03/12/2026"
        # Cambió el día (la app quedó abierta después de medianoche).
        creado.mostrar(2)
        assert creado.etiqueta_nombre.cget("text") == "Médicos"
        assert creado.etiqueta_fecha.cget("text") == "04/12/2026"
        # El atajo de la sección activa no cambia de sección, pero sí toma la fecha.
        creado.mostrar(2)
        assert creado.etiqueta_nombre.cget("text") == "Médicos"
        assert creado.etiqueta_fecha.cget("text") == "05/12/2026"
    finally:
        creado.destroy()


def test_al_mostrar(raiz):
    """
    Spec 002, RF-26: al mostrar una sección que tiene `al_mostrar`, se la
    llama (así Médicos recarga su lista de especialidades). No se la llama
    si se vuelve a pedir la sección que ya está a la vista. Las secciones
    sin `al_mostrar` siguen funcionando.
    """
    llamadas = []

    class SeccionConAviso(ttk.Frame):
        def al_mostrar(self):
            llamadas.append(self)

    secciones = _secciones_falsas()
    secciones[2] = (NOMBRES[2], SeccionConAviso)
    creado = MarcoPrincipal(raiz, secciones, hoy=lambda: date(2026, 12, 3))
    try:
        assert llamadas == []  # arranca en Turnos, que no la tiene
        creado.mostrar(2)
        assert llamadas == [creado.vistas[2]]
        creado.mostrar(2)  # ya estaba a la vista
        assert len(llamadas) == 1
        creado.mostrar(0)
        creado.botones[2].invoke()  # el clic en la barra lateral pasa por `mostrar`
        assert len(llamadas) == 2
        assert creado.activa == 2
    finally:
        creado.destroy()

"""
Tema "clinica_serena" de la app, armado con ttkbootstrap (spec 001).

Todos los colores y fuentes salen de `paleta.py`: este archivo solo los
aplica a los estilos de los widgets. No escribe colores propios.
"""
from tkinter import font as tkfont

from ttkbootstrap import Style
from ttkbootstrap.style.theme import ThemeDefinition
from ttkbootstrap.utils import scale_size

from .paleta import COLORES_ESTADO_TURNO, FUENTES, PALETA

NOMBRE_TEMA = "clinica_serena"

# Los 16 colores que pide ttkbootstrap para definir un tema. Algunos la app
# no los usa (success, info, warning), pero el tema los exige: también salen
# de la paleta para que ningún widget muestre un color ajeno.
COLORES_TEMA = {
    "primary": PALETA["principal"],
    "secondary": PALETA["texto_secundario"],
    "success": PALETA["principal"],
    "info": PALETA["principal"],
    "warning": PALETA["destructivo"],
    "danger": PALETA["destructivo"],
    "light": PALETA["fondo"],
    "dark": PALETA["barra_lateral"],
    "bg": PALETA["fondo"],
    "fg": PALETA["texto"],
    "selectbg": PALETA["fila_seleccionada"],
    "selectfg": PALETA["texto"],
    "border": PALETA["bordes"],
    "inputfg": PALETA["texto"],
    "inputbg": PALETA["campo"],
    "active": PALETA["fila_hover"],
}

# Fuentes con nombre de Tk: casi todos los widgets las usan si no se les
# indica otra, así que cambiarlas cambia la letra de toda la app.
_FUENTES_CON_NOMBRE = ("TkDefaultFont", "TkTextFont", "TkHeadingFont", "TkMenuFont")

# Partes del botón que se pintan con el color de fondo. ttkbootstrap usa las
# cuatro para dibujar el relleno y el borde.
_PARTES_DEL_RELLENO = ("background", "darkcolor", "lightcolor", "bordercolor")

# Colores y letra de los campos de texto de varias líneas (`tk.Text`, por
# ejemplo Dirección o Descripción). Son widgets de Tk clásicos: el tema no
# los pinta y, sin estas opciones, usan los colores del sistema.
OPCIONES_TEXTO_MULTILINEA = {
    "background": PALETA["campo"],
    "foreground": PALETA["texto"],
    "insertbackground": PALETA["texto"],
    "selectbackground": PALETA["fila_seleccionada"],
    "selectforeground": PALETA["texto"],
    "highlightthickness": 1,
    "highlightbackground": PALETA["bordes"],
    "highlightcolor": PALETA["foco"],
    "relief": "flat",
    "font": FUENTES["texto"],
}

# Colores y letra de las listas (`tk.Listbox`, por ejemplo las de
# especialidades, médicos y pacientes de Programar turno). También son
# widgets de Tk clásicos: sin estas opciones, la fila elegida sale con el
# azul del sistema, que no está en la paleta.
OPCIONES_LISTA = {
    "background": PALETA["campo"],
    "foreground": PALETA["texto"],
    "selectbackground": PALETA["fila_seleccionada"],
    "selectforeground": PALETA["texto"],
    "highlightthickness": 1,
    "highlightbackground": PALETA["bordes"],
    "highlightcolor": PALETA["foco"],
    "relief": "flat",
    "font": FUENTES["texto"],
}

# Etiqueta que lleva la fila de una tabla mientras el mouse está encima.
ETIQUETA_BAJO_MOUSE = "bajo_mouse"


def escalar(widget, medida):
    """
    Pasa una medida en píxeles (un número o una tupla de números) a la
    escala de la pantalla: igual con la escala de Windows al 100 %, 1,5 veces
    más grande al 150 %. La app dibuja en la resolución real de la pantalla
    (`high_dpi=True` en `run_app`) y la letra crece sola con la escala; las
    medidas que le hacen lugar al texto (anchos de columna, alto de fila,
    tamaño de las ventanas) tienen que crecer igual o el texto queda cortado.
    """
    if isinstance(medida, (tuple, list)):
        return tuple(scale_size(widget, m) for m in medida)
    return scale_size(widget, medida)


def aplicar_tema(root):
    """
    Activa el tema "clinica_serena" en la ventana `root` y ajusta fuentes,
    estilos propios, color del indicador de foco y colores de los botones al
    pasar el mouse o presionarlos.

    Se puede llamar más de una vez: el tema se registra solo si todavía no
    existe (cada ventana raíz nueva arranca con un estilo nuevo).
    """
    estilo = Style()
    if NOMBRE_TEMA not in estilo.theme_names():
        estilo.register_theme(ThemeDefinition(NOMBRE_TEMA, COLORES_TEMA, mode="light"))
    estilo.theme_use(NOMBRE_TEMA)

    _aplicar_fuentes(root, estilo)
    _aplicar_estilos_propios(root, estilo)
    _aplicar_estados_de_botones(estilo)
    _devolver_barra_espaciadora(root)


def _devolver_barra_espaciadora(root):
    """
    Hace que la barra espaciadora vuelva a activar el botón que tiene el foco
    (spec 002, RF-14). ttkbootstrap se la quita a todos los botones al crear
    la ventana y deja solo Enter; Enter sigue funcionando. Se usa la misma
    activación que trae Tk: el botón se ve presionado un instante y después
    ejecuta su acción.
    """
    root.bind_class("TButton", "<Key-space>", "ttk::button::activate %W")


def _aplicar_fuentes(root, estilo):
    """Pone la tipografía de la paleta en las fuentes con nombre y en los títulos."""
    familia, tamano = FUENTES["texto"]
    for nombre in _FUENTES_CON_NOMBRE:
        tkfont.nametofont(nombre, root=root).configure(family=familia, size=tamano)
    estilo.configure("TLabelframe.Label", font=FUENTES["titulo_recuadro"])
    estilo.configure("Treeview.Heading", font=FUENTES["etiqueta"])


def _aplicar_estilos_propios(root, estilo):
    """
    Estilos de la barra lateral, del encabezado y de las tablas. Los rellenos
    y el alto de fila pasan por `escalar`, para que crezcan con la letra.
    """
    estilo.configure("TButton", padding=escalar(root, 6))
    estilo.configure("TLabel", padding=escalar(root, 4))
    # La fila seleccionada usa los colores selectbg/selectfg del tema.
    estilo.configure("Treeview", rowheight=escalar(root, 28))
    # Indicador de foco de las tablas (RF-13): el borde pasa al color de foco,
    # igual que en los campos de texto. Sin esto el borde no cambiaba.
    estilo.map("Treeview", bordercolor=[("focus", PALETA["foco"])])
    # Tabla de Turnos con el texto de cada fila en el color de su estado
    # (spec 002, RF-18). Toma de "Treeview" la altura de fila, el fondo de la
    # fila elegida y el borde de foco. Solo cambia el color del texto: no
    # tiene uno para la fila elegida, porque en Tk ese color del estilo se
    # impone al de la etiqueta de la fila y el estado dejaría de verse.
    estilo.map("Estados.Treeview", foreground=[("disabled", PALETA["texto_deshabilitado"])])

    # Barra lateral: sección inactiva y sección activa. El indicador de foco
    # va blanco porque se dibuja sobre el relleno de color (RF-13).
    estilo.configure(
        "Lateral.TButton",
        background=PALETA["barra_lateral"],
        foreground=PALETA["texto_lateral"],
        font=FUENTES["lateral"],
        focuscolor=PALETA["blanco"],
        anchor="w",
    )
    estilo.configure(
        "LateralActiva.TButton",
        background=PALETA["lateral_activa"],
        foreground=PALETA["texto_lateral_activa"],
        font=FUENTES["lateral"],
        focuscolor=PALETA["blanco"],
        anchor="w",
    )
    # Margen interno de los botones de la barra lateral, para que cada
    # sección ocupe una franja cómoda de clic.
    for nombre_estilo in ("Lateral.TButton", "LateralActiva.TButton"):
        estilo.configure(nombre_estilo, padding=escalar(root, (18, 10)), borderwidth=0)
    estilo.configure("Lateral.TFrame", background=PALETA["barra_lateral"])

    # Encabezado: nombre de la sección activa y fecha de hoy.
    estilo.configure("Encabezado.TFrame", background=PALETA["encabezado"])
    estilo.configure(
        "Encabezado.TLabel",
        background=PALETA["encabezado"],
        foreground=PALETA["texto"],
    )
    estilo.configure(
        "EncabezadoTitulo.TLabel",
        background=PALETA["encabezado"],
        foreground=PALETA["texto"],
        font=FUENTES["titulo_encabezado"],
    )
    estilo.configure(
        "EncabezadoFecha.TLabel",
        background=PALETA["encabezado"],
        foreground=PALETA["texto_secundario"],
        font=FUENTES["texto"],
    )


def _aplicar_estados_de_botones(estilo):
    """
    Colores de los botones en reposo, al pasar el mouse ("hover"), al
    presionarlos ("pressed") y deshabilitados, tomados de la paleta en lugar
    de los tonos que calcula ttkbootstrap:
    - sin rol (Cancelar, Refrescar, Limpiar): blanco con borde, y con el
      mouse encima o presionado toma los colores de fila bajo el mouse y fila
      seleccionada; el indicador de foco es el de los elementos sin relleno;
    - principal: pasa al color de la barra lateral;
    - destructivo: queda igual (si no se fija, ttkbootstrap lo cambia a un
      rojo que no está en la paleta);
    - barra lateral: la sección inactiva se pinta con el color principal y la
      activa no cambia;
    - deshabilitado (todos): fondo de la ventana, borde y texto deshabilitado,
      un par que cumple el contraste mínimo (RF-12).
    """
    # Botón sin rol en reposo. Configurar el estilo también hace que
    # ttkbootstrap lo cree ahora, así no lo vuelve a crear (y pisa estos
    # colores) al aparecer el primer botón.
    estilo.configure(
        "TButton",
        background=PALETA["superficie"],
        darkcolor=PALETA["superficie"],
        lightcolor=PALETA["superficie"],
        bordercolor=PALETA["bordes"],
        foreground=PALETA["texto"],
        focuscolor=PALETA["foco"],
    )
    _mapear_estados(estilo, "TButton", PALETA["fila_hover"], PALETA["fila_seleccionada"],
                    borde=PALETA["bordes"])

    rellenos = {
        "primary.TButton": PALETA["barra_lateral"],
        "danger.TButton": PALETA["destructivo"],
        "Lateral.TButton": PALETA["principal"],
        "LateralActiva.TButton": PALETA["lateral_activa"],
    }
    for nombre_estilo, color in rellenos.items():
        # El indicador de foco va blanco sobre el relleno de color (RF-13).
        estilo.configure(nombre_estilo, focuscolor=PALETA["blanco"])
        _mapear_estados(estilo, nombre_estilo, color, color, borde=color)


# Colores del botón deshabilitado, por parte del botón.
_DESHABILITADO = {
    "background": PALETA["fondo"],
    "darkcolor": PALETA["fondo"],
    "lightcolor": PALETA["fondo"],
    "bordercolor": PALETA["bordes"],
    "foreground": PALETA["texto_deshabilitado"],
}


def _mapear_estados(estilo, nombre_estilo, color_hover, color_pressed, borde):
    """
    Fija con `estilo.map` los colores de `nombre_estilo` deshabilitado,
    presionado y con el mouse encima. `estilo.map` reemplaza la lista entera
    de cada parte, por eso cada lista lleva los tres estados.
    """
    for parte in _PARTES_DEL_RELLENO:
        color_de_borde = parte == "bordercolor"
        estilo.map(nombre_estilo, **{parte: [
            ("disabled", _DESHABILITADO[parte]),
            ("pressed !disabled", borde if color_de_borde else color_pressed),
            ("hover !disabled", borde if color_de_borde else color_hover),
        ]})
    estilo.map(
        nombre_estilo,
        foreground=[("disabled", _DESHABILITADO["foreground"])],
        focuscolor=[("disabled", _DESHABILITADO["foreground"])],
    )


def activar_fila_bajo_mouse(tabla):
    """
    Pinta con el color de "fila bajo el mouse" la fila de `tabla` (una
    Treeview) sobre la que está el puntero. La fila seleccionada no cambia de
    color. Se llama una vez, después de crear la tabla.
    """
    tabla.tag_configure(ETIQUETA_BAJO_MOUSE, background=PALETA["fila_hover"])
    # add="+" suma estas acciones a las que la tabla ya tenga, sin reemplazarlas.
    tabla.bind(
        "<Motion>",
        lambda evento: _marcar_fila_bajo_mouse(tabla, tabla.identify_row(evento.y)),
        add="+",
    )
    tabla.bind("<Leave>", lambda _evento: _sacar_fila_bajo_mouse(tabla), add="+")


def _marcar_fila_bajo_mouse(tabla, fila):
    """
    Deja la etiqueta solo en `fila` (el id de la fila bajo el mouse, o "" si
    el mouse no está sobre ninguna). Si la fila está seleccionada no la
    marca, para que conserve el color de selección.
    """
    for otra in tabla.tag_has(ETIQUETA_BAJO_MOUSE):
        if otra != fila or otra in tabla.selection():
            _quitar_etiqueta(tabla, otra)
    if fila and fila not in tabla.selection() and not tabla.tag_has(ETIQUETA_BAJO_MOUSE, fila):
        etiquetas = list(tabla.item(fila, "tags") or ())
        tabla.item(fila, tags=etiquetas + [ETIQUETA_BAJO_MOUSE])


def _sacar_fila_bajo_mouse(tabla):
    """Quita la etiqueta de todas las filas (el mouse salió de la tabla)."""
    for fila in tabla.tag_has(ETIQUETA_BAJO_MOUSE):
        _quitar_etiqueta(tabla, fila)


def _quitar_etiqueta(tabla, fila):
    """Quita la etiqueta de "fila bajo el mouse" de `fila`, sin tocar las otras."""
    etiquetas = [e for e in (tabla.item(fila, "tags") or ()) if e != ETIQUETA_BAJO_MOUSE]
    tabla.item(fila, tags=etiquetas)


def etiqueta_estado(estado):
    """
    Nombre de la etiqueta que pinta una fila de Turnos con el color de
    `estado` ("estado_Programado", por ejemplo). Si el estado no tiene color
    en la paleta devuelve None y la fila queda con el texto normal.
    """
    if estado not in COLORES_ESTADO_TURNO:
        return None
    return f"estado_{estado}"


def activar_colores_por_estado(tabla):
    """
    Prepara `tabla` (una Treeview de ttk) para mostrar el texto de cada fila
    con el color de su estado: le pone el estilo "Estados.Treeview" y define
    una etiqueta por estado. Después, cada fila tiene que llevar la etiqueta
    que devuelve `etiqueta_estado`. Se llama una vez, después de crear la
    tabla.
    """
    tabla.configure(style="Estados.Treeview")
    for estado, color in COLORES_ESTADO_TURNO.items():
        tabla.tag_configure(etiqueta_estado(estado), foreground=color)

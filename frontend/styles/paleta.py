"""
Paleta "Clínica serena", tipografía y tamaños de texto de la app (spec 001).

Es el único lugar donde se escriben colores y fuentes: las pantallas y el
tema (`theme.py`) los toman de acá. Cambiar un valor acá lo cambia en todas
las ventanas de la app (RF-11).

No importa Tkinter ni ttkbootstrap, para que los tests de contraste lo
puedan importar sin abrir ventanas.

Contraste mínimo AA (WCAG 2.1): relación entre el color del texto y el de su
fondo de al menos 4,5:1, calculada con la fórmula de las pautas de
accesibilidad WCAG 2.1 (la de `contraste()`).
"""

# Colores de la paleta, por uso (tabla de la spec 001).
PALETA = {
    "barra_lateral": "#0B3B4F",          # fondo de la barra lateral
    "texto_lateral": "#B8C7D1",          # texto de las secciones inactivas
    "lateral_activa": "#0F6E78",         # fondo de la sección activa
    "texto_lateral_activa": "#FFFFFF",   # texto de la sección activa
    "principal": "#0F6E78",              # botones principales
    "blanco": "#FFFFFF",                 # texto e indicador de foco sobre rellenos de color
    "fondo": "#F5F7F8",                  # fondo de la ventana
    "superficie": "#FFFFFF",             # tablas, recuadros, diálogos
    "encabezado": "#FFFFFF",             # fondo del encabezado
    "campo": "#FFFFFF",                  # fondo de los campos de texto
    "texto": "#1F2933",
    "texto_secundario": "#52606D",
    "texto_deshabilitado": "#66717E",
    "fila_seleccionada": "#D7ECEE",
    "fila_hover": "#EEF3F5",             # fila bajo el mouse
    "foco": "#0F6E78",                   # indicador de foco en elementos sin relleno de color
    "bordes": "#D9E2E7",                 # no se usa para texto
    "destructivo": "#B42318",            # solo para acciones que destruyen o cancelan datos
    # Color del texto de cada fila de la tabla de Turnos según el estado del
    # turno (spec 002). Cancelado usa el mismo rojo que Destructivo.
    "estado_programado": "#1F5FAD",
    "estado_atendido": "#1E6B3A",
    "estado_cancelado": "#B42318",
    "estado_inasistencia": "#8A4B08",
}

# Estado del turno (como lo guarda la base) -> color del texto de su fila.
COLORES_ESTADO_TURNO = {
    "Programado": PALETA["estado_programado"],
    "Atendido": PALETA["estado_atendido"],
    "Cancelado": PALETA["estado_cancelado"],
    "Inasistencia": PALETA["estado_inasistencia"],
}

# Pares (texto, fondo) que usa la app. Cada uno tiene que llegar a 4,5:1 (RF-12).
PARES_TEXTO_FONDO = [
    (PALETA["texto_lateral_activa"], PALETA["barra_lateral"]),
    (PALETA["texto_lateral"], PALETA["barra_lateral"]),
    (PALETA["blanco"], PALETA["principal"]),
    (PALETA["blanco"], PALETA["destructivo"]),
    (PALETA["texto"], PALETA["superficie"]),
    (PALETA["texto"], PALETA["fondo"]),
    (PALETA["texto"], PALETA["fila_seleccionada"]),
    (PALETA["texto"], PALETA["fila_hover"]),
    (PALETA["texto_secundario"], PALETA["superficie"]),
    (PALETA["texto_secundario"], PALETA["fondo"]),
    (PALETA["texto_deshabilitado"], PALETA["superficie"]),
    (PALETA["texto_deshabilitado"], PALETA["fondo"]),
]

# Pares (color de estado, fondo) de la tabla de Turnos: cada color de estado
# sobre la superficie, la fila elegida y la fila bajo el mouse, porque el
# texto conserva su color en los tres casos (spec 002, RF-18 y RF-19). Son 12
# y también tienen que llegar a 4,5:1. Van aparte de PARES_TEXTO_FONDO, que
# son los de la spec 001.
PARES_ESTADO_TURNO = [
    (color, PALETA[fondo])
    for color in COLORES_ESTADO_TURNO.values()
    for fondo in ("superficie", "fila_seleccionada", "fila_hover")
]

# Pares (indicador de foco, color sobre el que se dibuja). El indicador no es
# texto: alcanza con 3:1 (RF-13). En los botones rellenos va blanco porque el
# color principal sobre el botón principal no se vería.
PARES_FOCO = [
    (PALETA["foco"], PALETA["superficie"]),
    (PALETA["foco"], PALETA["fondo"]),
    (PALETA["blanco"], PALETA["principal"]),
    (PALETA["blanco"], PALETA["destructivo"]),
    (PALETA["blanco"], PALETA["barra_lateral"]),
]

# Excepción de RF-10, hasta la spec 005: los colores que hoy indican si un
# horario está libre u ocupado en Programar turno. Se copian tal cual de
# `programar_turno_dialog.py` y no forman parte de la paleta.
COLORES_HORARIO_PROVISORIOS = {
    "libre": {"relleno": "#90EE90", "borde": "green", "texto": "darkgreen"},
    "ocupado": {"relleno": "#CCCCCC", "borde": "gray", "texto": "gray"},
}

# Tipografía única. Si el equipo no tiene Segoe UI, Tk usa la del sistema.
FAMILIA = "Segoe UI"

# Lista cerrada de fuentes (RF-14). "Semibold" es la seminegrita de la spec.
FUENTES = {
    "texto": (FAMILIA, 10),                          # tablas, campos, botones
    "etiqueta": (f"{FAMILIA} Semibold", 10),         # etiqueta de campo
    "lateral": (FAMILIA, 11),                        # texto de la barra lateral
    "titulo_recuadro": (f"{FAMILIA} Semibold", 12),
    "titulo_encabezado": (f"{FAMILIA} Semibold", 18),  # nombre de la sección
}


def _luminancia(color):
    """Luminancia relativa de un color "#RRGGBB", según WCAG 2.1 (0 = negro, 1 = blanco)."""
    codigo = color.lstrip("#")
    canales = []
    for i in (0, 2, 4):
        c = int(codigo[i:i + 2], 16) / 255
        # Pasa del valor guardado en pantalla a la cantidad de luz real.
        c = c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
        canales.append(c)
    r, g, b = canales
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contraste(color_a, color_b):
    """
    Relación de contraste entre dos colores "#RRGGBB", de 1 (iguales) a 21
    (negro y blanco), con la fórmula de WCAG 2.1. El orden no importa.
    """
    l1, l2 = sorted((_luminancia(color_a), _luminancia(color_b)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)

"""
Test de colores y fuentes fijados en las pantallas (spec 001, RF-10, RF-11, RF-14).

Recorre cada archivo .py de `frontend/` (salvo `frontend/styles/`, donde
viven la paleta y el tema) y falla si encuentra:
- un código de color "#RGB" o "#RRGGBB" escrito como texto;
- un texto escrito directamente en un argumento de color (bg, fg, fill,
  foreground, etc.), por ejemplo "white", "red" o "gray";
- una fuente escrita directamente en `font=` (texto o tupla), o el nombre
  de una familia de letra (Arial, Courier, etc.) suelto en el código.

Lee el código con el árbol de sintaxis de Python (`ast`), sin abrir
ventanas, así no confunde comentarios con código.

La excepción de RF-10 (colores de libre y ocupado de Programar turno) no
choca con el test: esos colores se toman de
`paleta.COLORES_HORARIO_PROVISORIOS`, que está en `frontend/styles/`.

Mientras se limpian las pantallas, los archivos que todavía fallan están en
`PENDIENTES` y se marcan como "falla esperada" estricta: si un archivo de la
lista queda limpio, el test avisa para sacarlo de la lista.
"""
import ast
import re
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
FRONTEND = RAIZ / "frontend"

# Archivos que todavía tienen colores o fuentes fijados. Se limpian en las
# tareas T8 (diálogos de turnos) y T9 (diálogos de reportes).
PENDIENTES = {
    "frontend/dialogs/agregar_receta_dialog.py",
    "frontend/dialogs/atender_turno_dialog.py",
    "frontend/dialogs/filtro_fechas_dialog.py",
    "frontend/dialogs/programar_turno_dialog.py",
    "frontend/dialogs/ventana_reporte_dialog.py",
    "frontend/dialogs/ventana_tabla_especialidades.py",
    "frontend/dialogs/ventana_tabla_turnos_medico.py",
    "frontend/dialogs/ver_historial_dialog.py",
}

# Argumentos que reciben un color en Tkinter, ttk y ttkbootstrap.
ARGUMENTOS_DE_COLOR = {
    "bg", "fg", "background", "foreground", "fill", "outline",
    "activebackground", "activeforeground", "activefill", "activeoutline",
    "disabledbackground", "disabledforeground", "disabledfill",
    "highlightbackground", "highlightcolor", "selectbackground",
    "selectforeground", "selectcolor", "insertbackground", "troughcolor",
    "readonlybackground", "focuscolor", "bordercolor", "lightcolor",
    "darkcolor", "arrowcolor", "indicatorcolor", "fieldbackground",
}

# Familias de letra conocidas: escritas sueltas en el código son una fuente
# fijada aunque no estén en un argumento `font=` (por ejemplo, guardadas en
# una variable que después se pasa como fuente). Cuenta el nombre solo o
# seguido de un tamaño ("Arial 10 bold").
_FAMILIA_DE_LETRA = re.compile(
    r"^(arial|courier( new)?|helvetica|times( new roman)?|segoe ui( semibold| light)?"
    r"|consolas|verdana|tahoma|calibri|georgia|trebuchet ms|comic sans ms)(\s+\d.*)?$",
    re.IGNORECASE,
)

# `fill` también es la opción de `pack` que dice hacia dónde se estira un
# elemento ("x", "y", "both", "none"): esos valores no son colores.
_RELLENO_DE_PACK = {"x", "y", "both", "none"}

_CODIGO_DE_COLOR = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


def _es_texto(nodo):
    return isinstance(nodo, ast.Constant) and isinstance(nodo.value, str)


def _es_literal(nodo):
    """True si el nodo es un texto, un número o una tupla/lista solo de esas cosas."""
    if isinstance(nodo, ast.Constant):
        return True
    if isinstance(nodo, (ast.Tuple, ast.List)):
        return all(_es_literal(elemento) for elemento in nodo.elts)
    return False


def _es_familia_de_letra(texto):
    """True si el texto es una familia de letra conocida, sola o con tamaño."""
    return bool(_FAMILIA_DE_LETRA.match(texto.strip()))


def buscar_fijados(codigo):
    """
    Devuelve la lista de problemas encontrados en `codigo` (texto de un
    archivo .py), cada uno como "línea N: descripción". Lista vacía si no
    hay colores ni fuentes fijados.
    """
    problemas = []
    for nodo in ast.walk(ast.parse(codigo)):
        if _es_texto(nodo):
            if _CODIGO_DE_COLOR.match(nodo.value):
                problemas.append(f"línea {nodo.lineno}: código de color {nodo.value!r}")
            elif _es_familia_de_letra(nodo.value):
                problemas.append(f"línea {nodo.lineno}: familia de letra {nodo.value!r}")

        # Argumentos con nombre: bg="white", font=("Arial", 10), etc.
        if isinstance(nodo, ast.keyword) and nodo.arg:
            _revisar_argumento(nodo.arg, nodo.value, problemas)

        # Diccionarios con las mismas claves: {"fill": "red"}.
        if isinstance(nodo, ast.Dict):
            for clave, valor in zip(nodo.keys, nodo.values):
                if clave is not None and _es_texto(clave):
                    _revisar_argumento(clave.value, valor, problemas)
    return problemas


def _revisar_argumento(nombre, valor, problemas):
    """Suma a `problemas` si un argumento de color o de fuente recibe un literal."""
    if (
        nombre in ARGUMENTOS_DE_COLOR
        and _es_texto(valor)
        and valor.value != ""
        and not (nombre == "fill" and valor.value in _RELLENO_DE_PACK)
    ):
        problemas.append(f"línea {valor.lineno}: color fijado {nombre}={valor.value!r}")
    if nombre == "font" and _es_literal(valor):
        problemas.append(f"línea {valor.lineno}: fuente fijada font={ast.unparse(valor)}")


def _archivos_del_frontend():
    """Rutas (relativas a la raíz, con "/") de los .py de frontend/ salvo styles/."""
    archivos = []
    for ruta in sorted(FRONTEND.rglob("*.py")):
        relativa = ruta.relative_to(RAIZ).as_posix()
        if relativa.startswith("frontend/styles/"):
            continue
        archivos.append(relativa)
    return archivos


def _casos():
    casos = []
    for archivo in _archivos_del_frontend():
        marcas = []
        if archivo in PENDIENTES:
            marcas.append(pytest.mark.xfail(strict=True, reason="pendiente de limpiar (T8/T9)"))
        casos.append(pytest.param(archivo, marks=marcas, id=archivo))
    return casos


@pytest.mark.parametrize("archivo", _casos())
def test_sin_colores_ni_fuentes_fijados(archivo):
    """RF-10, RF-11, RF-14: el archivo toma colores y fuentes de frontend/styles/."""
    codigo = (RAIZ / archivo).read_text(encoding="utf-8")
    problemas = buscar_fijados(codigo)
    assert not problemas, f"{archivo}:\n" + "\n".join(problemas)


def test_pendientes_existen():
    """Cada archivo de PENDIENTES existe (evita nombres viejos en la lista)."""
    existentes = set(_archivos_del_frontend())
    assert PENDIENTES <= existentes, PENDIENTES - existentes


@pytest.mark.parametrize("codigo", [
    'w(bg="white")',
    'w(foreground="gray")',
    'c.create_rectangle(0, 0, 1, 1, fill="#90EE90")',
    'COLOR = "#fff"',
    'w(font=("Arial", 10, "bold"))',
    'w(font="Courier 9")',
    'FUENTE = ("Helvetica", 12)',
    'w(**{"fg": "darkblue"})',
])
def test_detecta_fijados(codigo):
    """El detector reconoce colores y fuentes escritos directamente."""
    assert buscar_fijados(codigo)


@pytest.mark.parametrize("codigo", [
    'w(bg=PALETA["fondo"])',
    'w(font=FUENTES["texto"])',
    'c.create_rectangle(0, 0, 1, 1, fill=COLORES_HORARIO_PROVISORIOS["libre"]["relleno"])',
    'w(bootstyle="primary")',
    'w(text="#1")',
    '# bg="white" en un comentario no cuenta',
    'w(text="Arial es una letra")',
    'w.pack(fill="both", expand=True)',
])
def test_no_detecta_lo_permitido(codigo):
    """Colores y fuentes tomados de la paleta (y textos comunes) no cuentan como fijados."""
    assert buscar_fijados(codigo) == []

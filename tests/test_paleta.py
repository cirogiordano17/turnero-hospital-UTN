"""
Tests de la paleta "Clínica serena" (spec 001, RF-10, RF-12, RF-13, RF-14;
spec 002, RF-19 y RF-20 para los colores por estado del turno).

Importan `frontend/styles/paleta.py`, que no usa Tkinter. El test de los
colores del tema importa además `frontend/styles/theme.py` (que carga
ttkbootstrap), pero tampoco abre ninguna ventana.
"""
import pytest

from frontend.styles.paleta import (
    COLORES_ESTADO_TURNO,
    COLORES_HORARIO_PROVISORIOS,
    FAMILIA,
    FUENTES,
    PALETA,
    PARES_ESTADO_TURNO,
    PARES_FOCO,
    PARES_TEXTO_FONDO,
    contraste,
)


# Pares del indicador de foco tal como figuran en la spec (tabla
# "Pares del indicador de foco"): (indicador, color sobre el que se dibuja).
PARES_FOCO_DE_LA_SPEC = {
    ("#0F6E78", "#FFFFFF"),
    ("#0F6E78", "#F5F7F8"),
    ("#FFFFFF", "#0F6E78"),
    ("#FFFFFF", "#B42318"),
    ("#FFFFFF", "#0B3B4F"),
}


# Colores por estado del turno y sus pares, tal como figuran en la spec 002
# (tablas "Colores por estado del turno" y "Pares de texto y fondo nuevos").
COLORES_ESTADO_DE_LA_SPEC = {
    "Programado": "#1F5FAD",
    "Atendido": "#1E6B3A",
    "Cancelado": "#B42318",
    "Inasistencia": "#8A4B08",
}
PARES_ESTADO_DE_LA_SPEC = {
    (color, fondo)
    for color in COLORES_ESTADO_DE_LA_SPEC.values()
    for fondo in ("#FFFFFF", "#D7ECEE", "#EEF3F5")
}


@pytest.mark.parametrize("texto, fondo", PARES_TEXTO_FONDO)
def test_pares_cumplen_minimo(texto, fondo):
    """RF-12: cada par de texto y fondo llega al contraste mínimo AA (4,5:1)."""
    assert contraste(texto, fondo) >= 4.5, f"{texto} sobre {fondo}"


def test_pares_texto_fondo_son_los_doce_de_la_spec():
    """La lista de pares de texto tiene los 12 de la spec, sin repetidos."""
    assert len(PARES_TEXTO_FONDO) == 12
    assert len(set(PARES_TEXTO_FONDO)) == 12


def test_pares_foco_cumplen_minimo():
    """RF-13: están los 5 pares de la spec y cada uno da al menos 3:1."""
    assert set(PARES_FOCO) == PARES_FOCO_DE_LA_SPEC
    assert len(PARES_FOCO) == 5
    for indicador, fondo in PARES_FOCO:
        assert contraste(indicador, fondo) >= 3.0, f"{indicador} sobre {fondo}"


def test_contraste_valores_conocidos():
    """La fórmula da los valores de referencia y los que anota la spec."""
    assert contraste("#FFFFFF", "#000000") == pytest.approx(21.0)
    assert contraste("#000000", "#FFFFFF") == pytest.approx(21.0)
    assert contraste("#FFFFFF", "#FFFFFF") == pytest.approx(1.0)
    assert contraste("#0F6E78", "#0F6E78") == pytest.approx(1.0)
    # Valores redondeados de las tablas de la spec.
    assert contraste("#FFFFFF", "#0F6E78") == pytest.approx(5.96, abs=0.01)
    assert contraste("#FFFFFF", "#B42318") == pytest.approx(6.57, abs=0.01)
    assert contraste("#0F6E78", "#F5F7F8") == pytest.approx(5.55, abs=0.01)
    assert contraste("#FFFFFF", "#0B3B4F") == pytest.approx(12.0, abs=0.05)
    assert contraste("#66717E", "#F5F7F8") == pytest.approx(4.6, abs=0.05)


def test_contraste_acepta_minusculas():
    """El código de color se compara sin importar mayúsculas."""
    assert contraste("#ffffff", "#0f6e78") == pytest.approx(
        contraste("#FFFFFF", "#0F6E78")
    )


def test_pares_usan_colores_de_la_paleta():
    """RF-10: cada color de los pares de texto y de foco está en la paleta."""
    colores = set(PALETA.values())
    for a, b in list(PARES_TEXTO_FONDO) + list(PARES_FOCO):
        assert a in colores, a
        assert b in colores, b


def test_paleta_valores_de_la_spec():
    """La paleta tiene exactamente los colores de la tabla de la spec."""
    assert set(PALETA.values()) == {
        "#0B3B4F", "#B8C7D1", "#0F6E78", "#FFFFFF", "#F5F7F8", "#1F2933",
        "#52606D", "#66717E", "#D7ECEE", "#EEF3F5", "#D9E2E7", "#B42318",
        # Colores por estado del turno (spec 002). Cancelado usa el mismo
        # valor que Destructivo (#B42318), que ya está arriba.
        "#1F5FAD", "#1E6B3A", "#8A4B08",
    }


def test_pares_estado_turno():
    """
    RF-19 y RF-20 (spec 002): los cuatro colores de estado están en la paleta
    con los valores de la spec, y los 12 pares (cada color sobre la
    superficie, la fila elegida y la fila bajo el mouse) son los de la spec y
    llegan a 4,5:1.
    """
    assert COLORES_ESTADO_TURNO == COLORES_ESTADO_DE_LA_SPEC
    colores = set(PALETA.values())
    for color in COLORES_ESTADO_TURNO.values():
        assert color in colores, color
    assert len(PARES_ESTADO_TURNO) == 12
    assert set(PARES_ESTADO_TURNO) == PARES_ESTADO_DE_LA_SPEC
    for texto, fondo in PARES_ESTADO_TURNO:
        assert contraste(texto, fondo) >= 4.5, f"{texto} sobre {fondo}"


def test_colores_horario_provisorios_fuera_de_la_paleta():
    """La excepción de RF-10 vive aparte y no se mezcla con la paleta."""
    assert set(COLORES_HORARIO_PROVISORIOS) == {"libre", "ocupado"}
    for colores in COLORES_HORARIO_PROVISORIOS.values():
        assert set(colores) == {"relleno", "borde", "texto"}


def test_fuentes_lista_cerrada():
    """RF-14: los 5 usos y tamaños de la spec, todos con Segoe UI."""
    assert FAMILIA == "Segoe UI"
    assert FUENTES == {
        "texto": ("Segoe UI", 10),
        "etiqueta": ("Segoe UI Semibold", 10),
        "lateral": ("Segoe UI", 11),
        "titulo_recuadro": ("Segoe UI Semibold", 12),
        "titulo_encabezado": ("Segoe UI Semibold", 18),
    }
    for familia, _tamano in FUENTES.values():
        assert familia.startswith(FAMILIA)


def test_colores_del_tema_en_la_paleta():
    """RF-10, RF-11: los 16 colores del tema "clinica_serena" salen de la paleta."""
    from frontend.styles.theme import COLORES_TEMA

    colores = set(PALETA.values())
    assert len(COLORES_TEMA) == 16
    for nombre, color in COLORES_TEMA.items():
        assert color in colores, f"{nombre} = {color}"
    # Los dos colores que más se ven, tal como los fija el plan.
    assert COLORES_TEMA["primary"] == PALETA["principal"]
    assert COLORES_TEMA["danger"] == PALETA["destructivo"]
    assert COLORES_TEMA["selectbg"] == PALETA["fila_seleccionada"]

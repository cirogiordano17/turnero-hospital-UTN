"""
Tests del diálogo de rango de fechas de Reportes (spec 001, RF-20).

El selector de fecha de ttkbootstrap devuelve `datetime`; las consultas de
los reportes siempre recibieron `date`. Estos tests llaman a `_aceptar` con
un objeto falso en lugar de la ventana, así no abren pantalla: los campos
de fecha falsos devuelven `datetime` como el selector real.
"""
from datetime import date, datetime
from types import SimpleNamespace

from frontend.dialogs import filtro_fechas_dialog
from frontend.dialogs.filtro_fechas_dialog import FiltrFechasDialog


class _CampoFecha:
    """Reemplaza al selector de fecha: devuelve siempre el mismo `datetime`."""

    def __init__(self, valor):
        self._valor = valor

    def get_date(self):
        return self._valor


def _dialogo_falso(inicio, fin):
    """Objeto con lo que `_aceptar` usa del diálogo; anota qué recibe el callback."""
    recibido = []
    dialogo = SimpleNamespace(
        entrada_inicio=_CampoFecha(inicio),
        entrada_fin=_CampoFecha(fin),
        destroy=lambda: None,
        callback=lambda *fechas: recibido.append(fechas),
    )
    return dialogo, recibido


def test_aceptar_pasa_date_al_callback():
    """RF-20: el reporte recibe `date` (no `datetime`), como antes de la spec."""
    dialogo, recibido = _dialogo_falso(datetime(2025, 11, 1, 0, 0), datetime(2025, 11, 30, 0, 0))

    FiltrFechasDialog._aceptar(dialogo)

    assert recibido == [(date(2025, 11, 1), date(2025, 11, 30))]
    for fecha in recibido[0]:
        assert type(fecha) is date


def test_aceptar_rechaza_inicio_posterior_al_fin(monkeypatch):
    """RF-20: con inicio después del fin muestra el error y no genera el reporte."""
    errores = []
    monkeypatch.setattr(filtro_fechas_dialog.messagebox, "showerror",
                        lambda *args, **kwargs: errores.append(args))
    dialogo, recibido = _dialogo_falso(datetime(2025, 12, 2), datetime(2025, 12, 1))

    FiltrFechasDialog._aceptar(dialogo)

    assert recibido == []
    assert len(errores) == 1

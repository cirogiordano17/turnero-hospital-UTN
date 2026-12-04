"""
Tests de las tablas de sección con su barra de acciones (spec 002).

Construyen la vista real con un controlador falso (sin base), dentro de la
ventana raíz oculta de `conftest.py`. Los diálogos y los avisos de sí/no se
reemplazan por funciones que anotan la llamada. Si no hay pantalla, se
saltean.

Por ahora cubren la sección Turnos (T8).
"""
from datetime import date

import pytest

from frontend.views import turnos_view
from frontend.views.turnos_view import TurnosView

# Día fijo para la regla de "turno con acciones".
HOY = date(2026, 12, 4)

# Un turno de cada estado, uno pasado y uno con un estado sin color.
# Las claves son las que devuelve `obtener_turnos_con_doble_filtro`.
TURNOS = [
    {"id_turno": 1, "estado": "Programado", "fecha": date(2026, 12, 4)},   # hoy
    {"id_turno": 2, "estado": "Programado", "fecha": date(2026, 12, 10)},  # futuro
    {"id_turno": 3, "estado": "Programado", "fecha": date(2026, 12, 1)},   # pasado
    {"id_turno": 4, "estado": "Atendido", "fecha": date(2026, 12, 4)},
    {"id_turno": 5, "estado": "Cancelado", "fecha": date(2026, 12, 10)},
    {"id_turno": 6, "estado": "Inasistencia", "fecha": date(2026, 12, 4)},
    {"id_turno": 7, "estado": "Otro", "fecha": date(2026, 12, 10)},
]
CON_ACCIONES = {1, 2}

CODIGO_ENTER = 13
CODIGO_SUPR = 46


def _turno(datos):
    turno = {
        "paciente": f"Paciente {datos['id_turno']}",
        "medico": "Médico Uno",
        "consultorio": 3,
        "especialidad": "Cardiología",
        "hora_inicio": "09:00:00",
        "hora_fin": "09:30:00",
    }
    turno.update(datos)
    return turno


class ControladorFalso:
    """Anota los filtros pedidos y las acciones; responde lo que se le indica."""

    def __init__(self):
        self.filtros = []
        self.turnos = [_turno(t) for t in TURNOS]
        self.cancelados = []
        self.inasistencias = []
        self.respuesta = (True, "ok")

    def obtener_turnos_con_doble_filtro(self, filtro_fecha, filtro_estado):
        self.filtros.append((filtro_fecha, filtro_estado))
        return list(self.turnos)

    def cancelar_turno(self, id_turno):
        self.cancelados.append(id_turno)
        return self.respuesta

    def registrar_inasistencia(self, id_turno):
        self.inasistencias.append(id_turno)
        return self.respuesta


class Avisos:
    """Reemplaza los avisos de `messagebox` y anota cada llamada."""

    def __init__(self, monkeypatch):
        self.llamadas = []
        self.respuesta_si_no = True
        for nombre in ("showinfo", "showerror", "showwarning"):
            monkeypatch.setattr(turnos_view.messagebox, nombre, self._anotar(nombre))
        monkeypatch.setattr(turnos_view.messagebox, "askyesno", self._preguntar)

    def _anotar(self, nombre):
        def aviso(titulo, texto, **_opciones):
            self.llamadas.append((nombre, titulo, texto))
        return aviso

    def _preguntar(self, titulo, texto, **_opciones):
        self.llamadas.append(("askyesno", titulo, texto))
        return self.respuesta_si_no

    def nombres(self):
        return [llamada[0] for llamada in self.llamadas]


@pytest.fixture
def turnos(raiz, monkeypatch):
    """La vista de Turnos con el controlador falso, avisos anotados y `hoy` fijo."""
    controlador = ControladorFalso()
    monkeypatch.setattr(turnos_view, "TurnoController", lambda: controlador)
    dialogos = []

    class DialogoFalso:
        """Abre una ventana y la cierra enseguida, así `wait_window` vuelve."""

        def __init__(self, padre, datos):
            dialogos.append(datos)
            self.window = turnos_view.tk.Toplevel(padre)
            self.window.after(10, self.window.destroy)

    monkeypatch.setattr(turnos_view, "AtenderTurnoDialog", DialogoFalso)
    avisos = Avisos(monkeypatch)
    vista = TurnosView(raiz, hoy=lambda: HOY)
    vista.pack(fill="both", expand=True)
    raiz.update()
    vista.controlador_falso = controlador
    vista.avisos = avisos
    vista.dialogos = dialogos
    yield vista
    vista.destroy()


def _elegir(vista, id_turno):
    vista.tree.selection_set(str(id_turno))
    vista.tree.focus(str(id_turno))
    vista.tree.update()


def _habilitados(vista):
    return [not boton.instate(["disabled"]) for boton in vista.tabla_acciones.botones]


def _tecla(vista, keysym, keycode):
    vista.tree.focus_force()
    vista.tree.update()
    vista.tree.event_generate("<KeyPress>", keysym=keysym, keycode=keycode)
    vista.tree.update()


# --- Barra y columnas (RF-1, RF-2, RF-3) ---

def test_turnos_botones_en_orden(turnos):
    """RF-1 y RF-3: Atender (principal), Cancelar turno y No asistió (destructivos)."""
    botones = turnos.tabla_acciones.botones
    assert [b.cget("text") for b in botones] == ["Atender", "Cancelar turno", "No asistió"]
    assert [b.cget("style") for b in botones] == ["primary.TButton", "danger.TButton", "danger.TButton"]


def test_turnos_sin_columna_acciones(turnos):
    """RF-2: la tabla no tiene la columna "Acciones" y la vista ya no atiende el clic."""
    assert tuple(turnos.tree["columns"]) == (
        "ID", "Paciente", "Médico", "Consult.", "Especialidad", "Fecha", "Horario", "Estado",
    )
    assert not hasattr(turnos, "_on_tree_click")


def test_turnos_clic_solo_elige(turnos, visible):
    """RF-2: un clic en cualquier parte de una fila la elige y no hace ninguna acción."""
    turnos.tree.update()
    x, y, ancho, alto = turnos.tree.bbox("1")
    for posicion in (5, ancho // 2, ancho - 5):
        turnos.tree.event_generate("<Button-1>", x=x + posicion, y=y + alto // 2)
        turnos.tree.event_generate("<ButtonRelease-1>", x=x + posicion, y=y + alto // 2)
        turnos.tree.update()
    assert turnos.tree.selection() == ("1",)
    assert turnos.avisos.llamadas == []
    assert turnos.dialogos == []
    assert turnos.controlador_falso.cancelados == []


# --- Habilitación según el turno (RF-5, RF-6) ---

def test_turnos_habilitacion_por_estado_y_fecha(turnos):
    """RF-5 y RF-6: solo los Programados de hoy en adelante tienen acciones."""
    assert _habilitados(turnos) == [False, False, False]
    for datos in TURNOS:
        _elegir(turnos, datos["id_turno"])
        esperado = datos["id_turno"] in CON_ACCIONES
        assert _habilitados(turnos) == [esperado] * 3, datos


def test_turnos_hoy_se_toma_en_cada_carga(raiz, monkeypatch):
    """Caso límite de medianoche: la regla usa el día de la última carga."""
    controlador = ControladorFalso()
    monkeypatch.setattr(turnos_view, "TurnoController", lambda: controlador)
    dias = iter([date(2026, 12, 4), date(2026, 12, 5)])
    vista = TurnosView(raiz, hoy=lambda: next(dias))
    try:
        _elegir(vista, 1)  # Programado del 4/12
        assert _habilitados(vista) == [True, True, True]
        vista._refresh()  # ya es 5/12
        assert _habilitados(vista) == [False, False, False]
    finally:
        vista.destroy()


# --- Teclado (RF-11, RF-12, RF-13, RF-15) ---

def test_turnos_enter_abre_atender(turnos, visible):
    """RF-11 y RF-4: Enter abre Atender con los datos de la fila; el foco vuelve a la tabla."""
    _elegir(turnos, 2)
    _tecla(turnos, "Return", CODIGO_ENTER)
    turnos.update()
    assert len(turnos.dialogos) == 1
    datos = turnos.dialogos[0]
    assert datos["id"] == 2
    assert datos["paciente"] == "Paciente 2"
    assert datos["estado"] == "Programado"
    assert datos["fecha"] == "2026-12-10"
    assert datos["horario"] == "09:00:00 - 09:30:00"
    assert turnos.tree.focus_get() is turnos.tree


def test_turnos_supr_pregunta_cancelar(turnos, visible):
    """RF-12 y RF-15: Supr pide confirmar la cancelación; con "No" no cambia nada."""
    turnos.avisos.respuesta_si_no = False
    _elegir(turnos, 1)
    _tecla(turnos, "Delete", CODIGO_SUPR)
    assert turnos.avisos.llamadas == [("askyesno", "Confirmar", "¿Deseas cancelar el turno de Paciente 1?")]
    assert turnos.controlador_falso.cancelados == []
    assert turnos.tree.selection() == ("1",)
    assert turnos.tree.focus_get() is turnos.tree


def test_turnos_teclas_sin_acciones_no_hacen_nada(turnos, visible):
    """RF-13: con un turno Atendido elegido, Enter y Supr no hacen nada."""
    _elegir(turnos, 4)
    _tecla(turnos, "Return", CODIGO_ENTER)
    _tecla(turnos, "Delete", CODIGO_SUPR)
    assert turnos.avisos.llamadas == []
    assert turnos.dialogos == []


# --- Cancelar y No asistió (RF-9) ---

def test_turnos_cancelar_bien(turnos):
    """RF-9: confirma, cancela por el controlador, avisa con el texto de hoy y recarga."""
    _elegir(turnos, 1)
    cargas = len(turnos.controlador_falso.filtros)
    turnos.tabla_acciones.botones[1].invoke()
    assert turnos.controlador_falso.cancelados == [1]
    assert turnos.avisos.nombres() == ["askyesno", "showinfo"]
    assert turnos.avisos.llamadas[1][1:] == ("Éxito", "✓ Turno cancelado correctamente")
    assert len(turnos.controlador_falso.filtros) == cargas + 1


def test_turnos_cancelar_con_error_avisa_y_recarga(turnos):
    """RF-9: si el controlador responde error, muestra el motivo y recarga la tabla."""
    turnos.controlador_falso.respuesta = (False, "El turno #1 ya no está en estado 'Programado'")
    _elegir(turnos, 1)
    cargas = len(turnos.controlador_falso.filtros)
    turnos.tabla_acciones.botones[1].invoke()
    assert turnos.avisos.nombres() == ["askyesno", "showerror"]
    assert turnos.avisos.llamadas[1][1:] == ("Error", "El turno #1 ya no está en estado 'Programado'")
    assert len(turnos.controlador_falso.filtros) == cargas + 1


def test_turnos_no_asistio_bien(turnos):
    """RF-9: No asistió con los textos de hoy."""
    _elegir(turnos, 2)
    turnos.tabla_acciones.botones[2].invoke()
    assert turnos.controlador_falso.inasistencias == [2]
    assert turnos.avisos.llamadas == [
        ("askyesno", "Confirmar", "¿Marcar como 'No Asistió' el turno de Paciente 2?"),
        ("showinfo", "Éxito", "✓ Turno marcado como inasistencia"),
    ]


def test_turnos_no_asistio_con_error_avisa_y_recarga(turnos):
    """RF-9: el error de No asistió también se avisa y recarga."""
    turnos.controlador_falso.respuesta = (False, "No se pudo cambiar estado")
    _elegir(turnos, 2)
    cargas = len(turnos.controlador_falso.filtros)
    turnos.tabla_acciones.botones[2].invoke()
    assert turnos.avisos.llamadas[-1] == ("showerror", "Error", "No se pudo cambiar estado")
    assert len(turnos.controlador_falso.filtros) == cargas + 1


# --- Colores por estado (RF-18) ---

def test_turnos_etiquetas_de_color(turnos):
    """RF-18: cada fila lleva la etiqueta de su estado; un estado sin color, ninguna."""
    assert turnos.tree.cget("style") == "Estados.Treeview"
    for datos in TURNOS:
        etiquetas = turnos.tree.item(str(datos["id_turno"]), "tags")
        etiquetas_estado = [e for e in etiquetas if str(e).startswith("estado_")]
        if datos["estado"] == "Otro":
            assert etiquetas_estado == []
        else:
            assert etiquetas_estado == [f"estado_{datos['estado']}"]
    # La palabra del estado sigue escrita (RNF-2).
    assert turnos.tree.set("4", "Estado") == "Atendido"


# --- Filtros (RF-21) ---

def test_turnos_filtros_arrancan_en_hoy_y_programados(turnos):
    """RF-21: dos listas de solo lectura, en la fila de Programar, con Hoy y Programados."""
    assert str(turnos.combo_fecha.cget("state")) == "readonly"
    assert str(turnos.combo_estado.cget("state")) == "readonly"
    assert turnos.combo_fecha.get() == "📅 Hoy"
    assert turnos.combo_estado.get() == "✓ Programados"
    assert turnos.controlador_falso.filtros[0] == ("hoy", "programados")
    assert turnos.combo_fecha.master is turnos.boton_programar.master
    assert turnos.combo_estado.master is turnos.boton_programar.master
    rotulos = [w.cget("text") for w in turnos.combo_fecha.master.winfo_children()
               if w.winfo_class() == "TLabel"]
    assert rotulos == ["Fecha:", "Estado:"]


def test_turnos_cada_opcion_pide_su_filtro(turnos):
    """RF-21: cada opción elegida recarga con el par de valores de hoy."""
    fechas = {"📅 Hoy": "hoy", "📆 Próximos": "proximos", "📋 Todos": "todos"}
    estados = {
        "📋 Todos": "todos_estados", "✓ Programados": "programados", "✅ Atendidos": "atendidos",
        "❌ Cancelados": "cancelados", "⚠️ Inasistencia": "inasistencia",
    }
    assert list(turnos.combo_fecha["values"]) == list(fechas)
    assert list(turnos.combo_estado["values"]) == list(estados)
    for texto_fecha, valor_fecha in fechas.items():
        turnos.combo_fecha.set(texto_fecha)
        turnos.combo_fecha.event_generate("<<ComboboxSelected>>")
        for texto_estado, valor_estado in estados.items():
            turnos.combo_estado.set(texto_estado)
            turnos.combo_estado.event_generate("<<ComboboxSelected>>")
            turnos.update()
            assert turnos.controlador_falso.filtros[-1] == (valor_fecha, valor_estado)

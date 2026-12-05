"""
Tests de las tablas de sección con su barra de acciones (spec 002).

Construyen la vista real con un controlador falso (sin base), dentro de la
ventana raíz oculta de `conftest.py`. Los diálogos y los avisos de sí/no se
reemplazan por funciones que anotan la llamada. Si no hay pantalla, se
saltean.

Turnos (T8) primero; después Pacientes, Médicos y Especialidades (T9).
"""
from datetime import date

import pytest

from frontend.styles.theme import escalar
from frontend.views import especialidades_view, medicos_view, pacientes_view, turnos_view
from frontend.views.especialidades_view import EspecialidadesView
from frontend.views.medicos_view import MedicosView
from frontend.views.pacientes_view import PacientesView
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


# =====================================================================
# Pacientes, Médicos y Especialidades (T9)
# =====================================================================

PACIENTES = [
    {"id": 1, "nombre": "Ana", "apellido": "Gómez", "telefono": "03511234567",
     "nacimiento": "1990-05-01", "direccion": "Calle 1"},
    {"id": 2, "nombre": "Bruno", "apellido": "Díaz", "telefono": "3517654321",
     "nacimiento": "1985-02-10", "direccion": "Calle 2"},
    {"id": 3, "nombre": "Carla", "apellido": "Ruiz", "telefono": "3510000000",
     "nacimiento": "2000-11-30", "direccion": "Calle 3"},
]

# Filas como las devuelve la consulta de `medicos_view._refresh`.
MEDICOS = [
    {"matricula": 101, "nombre": "Ana", "apellido": "Martínez", "telefono": "351111",
     "email": "ana@example.com", "fecha_ingreso": date(2020, 1, 2), "especialidades": "Pediatría"},
    {"matricula": 102, "nombre": "Pablo", "apellido": "López", "telefono": "351222",
     "email": "pablo@example.com", "fecha_ingreso": date(2021, 3, 4), "especialidades": "Cardiología, Clínica"},
]

ESPECIALIDADES = [
    {"id": 1, "nombre": "Cardiología", "descripcion": "Corazón"},
    {"id": 2, "nombre": "Pediatría", "descripcion": "Niños"},
    {"id": 3, "nombre": "Clínica", "descripcion": "General"},
]


class PacientesFalso:
    def __init__(self):
        self.pacientes = [dict(p) for p in PACIENTES]
        self.historiales = {2: [{"fecha": "2026-11-01", "diagnostico": "Control"}]}
        self.bajas = []
        self.cargas = 0

    def obtener_pacientes(self):
        self.cargas += 1
        return [dict(p) for p in self.pacientes]

    def obtener_historial(self, id_paciente):
        return self.historiales.get(int(id_paciente), [])

    def dar_de_baja_paciente(self, id_paciente):
        self.bajas.append(id_paciente)
        self.pacientes = [p for p in self.pacientes if p["id"] != int(id_paciente)]
        return True, "Paciente dado de baja"


class MedicosFalso:
    def __init__(self):
        self.especialidades = [dict(e) for e in ESPECIALIDADES]
        self.medicos = [dict(m) for m in MEDICOS]
        self.bajas = []

    def listar_especialidades_activas(self):
        return [dict(e) for e in self.especialidades]

    def dar_de_baja(self, matricula):
        self.bajas.append(matricula)
        self.medicos = [m for m in self.medicos if m["matricula"] != int(matricula)]
        return True, "Médico dado de baja"


class BaseMedicosFalsa:
    """Reemplaza a `Database` en `medicos_view`: devuelve los médicos del controlador falso."""

    def __init__(self, controlador):
        self.controlador = controlador

    def conectar(self):
        return True

    def obtener_registros(self, _consulta):
        return [dict(m) for m in self.controlador.medicos]

    def desconectar(self):
        pass


class EspecialidadesFalso:
    def __init__(self):
        self.especialidades = [dict(e) for e in ESPECIALIDADES]
        self.bajas = []

    def listar(self):
        return [dict(e) for e in self.especialidades]

    def dar_de_baja(self, id_especialidad):
        self.bajas.append(id_especialidad)
        self.especialidades = [e for e in self.especialidades if e["id"] != int(id_especialidad)]
        return True, "Especialidad dada de baja"


def _dialogo_falso(modulo, registro):
    """Un diálogo que anota con qué datos se abrió y se cierra solo."""

    class DialogoFalso:
        def __init__(self, padre, *datos):
            registro.append(datos)
            self.window = modulo.tk.Toplevel(padre)
            self.window.after(10, self.window.destroy)

    return DialogoFalso


def _armar(raiz, vista):
    vista.pack(fill="both", expand=True)
    raiz.update()
    return vista


@pytest.fixture
def pacientes(raiz, monkeypatch):
    controlador = PacientesFalso()
    monkeypatch.setattr(pacientes_view, "PacientesController", lambda: controlador)
    modificados, historiales = [], []
    monkeypatch.setattr(pacientes_view, "ModificarPacienteDialog", _dialogo_falso(pacientes_view, modificados))
    monkeypatch.setattr(pacientes_view, "VerHistorialDialog", _dialogo_falso(pacientes_view, historiales))
    avisos = Avisos(monkeypatch)
    vista = _armar(raiz, PacientesView(raiz))
    vista.controlador_falso, vista.avisos = controlador, avisos
    vista.modificados, vista.historiales = modificados, historiales
    yield vista
    vista.destroy()


@pytest.fixture
def medicos(raiz, monkeypatch):
    controlador = MedicosFalso()
    monkeypatch.setattr(medicos_view, "MedicosController", lambda: controlador)
    monkeypatch.setattr(medicos_view, "Database", lambda: BaseMedicosFalsa(controlador))
    modificados = []
    monkeypatch.setattr(medicos_view, "ModificarMedicoDialog", _dialogo_falso(medicos_view, modificados))
    avisos = Avisos(monkeypatch)
    vista = _armar(raiz, MedicosView(raiz))
    vista.controlador_falso, vista.avisos, vista.modificados = controlador, avisos, modificados
    yield vista
    vista.destroy()


@pytest.fixture
def especialidades(raiz, monkeypatch):
    controlador = EspecialidadesFalso()
    monkeypatch.setattr(especialidades_view, "EspecialidadesController", lambda: controlador)
    modificados = []
    monkeypatch.setattr(especialidades_view, "ModificarEspecialidadDialog",
                        _dialogo_falso(especialidades_view, modificados))
    avisos = Avisos(monkeypatch)
    vista = _armar(raiz, EspecialidadesView(raiz))
    vista.controlador_falso, vista.avisos, vista.modificados = controlador, avisos, modificados
    yield vista
    vista.destroy()


# Lo que cambia entre las tres secciones: botones, columnas, una fila de
# ejemplo (clave), el texto de la confirmación de baja y los datos que
# recibe Modificar.
SECCIONES_T9 = {
    "pacientes": {
        "botones": ["Modificar", "Historial", "Dar de baja"],
        "estilos": ["primary.TButton", "", "danger.TButton"],  # "": botón sin rol
        "columnas": ("id", "nombre", "apellido", "telefono", "nacimiento", "direccion"),
        "clave": "1",
        "confirmacion": "¿Deseas dar de baja a Ana Gómez?",
        "exito": "Ana Gómez ha sido dado de baja",
        "modificar": {"id_paciente": 1, "nombre": "Ana", "apellido": "Gómez", "telefono": "03511234567",
                      "nacimiento": "1990-05-01", "direccion": "Calle 1"},
        "rotulos": ["Buscar por nombre o ID:"],
        "busqueda": ("bru", ("2",)),
    },
    "medicos": {
        "botones": ["Modificar", "Dar de baja"],
        "estilos": ["primary.TButton", "danger.TButton"],
        "columnas": ("matricula", "nombre", "apellido", "telefono", "email", "fecha_alta", "especialidades"),
        "clave": "101",
        "confirmacion": "¿Deseas dar de baja a Ana Martínez?",
        "exito": "✓ Ana Martínez dado de baja correctamente",
        "modificar": {"matricula": 101, "nombre": "Ana", "apellido": "Martínez", "telefono": "351111",
                      "email": "ana@example.com", "fecha_alta": "2020-01-02"},
        # Rótulos cortos de la tabla "Textos": con los de antes la fila no entra (RF-23).
        "rotulos": ["Buscar:", "Especialidad:"],
        "busqueda": ("102", ("102",)),
    },
    "especialidades": {
        "botones": ["Modificar", "Dar de baja"],
        "estilos": ["primary.TButton", "danger.TButton"],
        "columnas": ("id", "nombre", "descripcion"),
        "clave": "1",
        "confirmacion": "¿Deseas dar de baja la especialidad 'Cardiología'?",
        "exito": "✓ Especialidad 'Cardiología' dada de baja correctamente",
        "modificar": {"id": 1, "nombre": "Cardiología", "descripcion": "Corazón"},
        "rotulos": ["Buscar por nombre:"],
        "busqueda": ("logía", ("1",)),
    },
}


@pytest.fixture(params=list(SECCIONES_T9))
def seccion(request):
    """Cada una de las tres vistas, con lo que se espera de ella."""
    vista = request.getfixturevalue(request.param)
    vista.esperado = SECCIONES_T9[request.param]
    return vista


def _elegir_clave(vista, clave):
    vista.tree.selection_set(clave)
    vista.tree.focus(clave)
    vista.tree.update()


# --- Barra y columnas (RF-1, RF-2, RF-3) ---

def test_t9_botones_en_orden(seccion):
    """RF-1 y RF-3: botones de la sección, en orden y con su estilo."""
    botones = seccion.tabla_acciones.botones
    assert [b.cget("text") for b in botones] == seccion.esperado["botones"]
    assert [b.cget("style") for b in botones] == seccion.esperado["estilos"]


def test_t9_sin_columna_acciones(seccion):
    """RF-2: la tabla no tiene la columna "Acciones" y la vista ya no atiende el clic."""
    assert tuple(seccion.tree["columns"]) == seccion.esperado["columnas"]
    assert not hasattr(seccion, "_on_tree_click")


def test_t9_clic_solo_elige(seccion, visible):
    """RF-2: un clic en cualquier parte de una fila la elige y no hace ninguna acción."""
    clave = seccion.esperado["clave"]
    seccion.tree.update()
    x, y, ancho, alto = seccion.tree.bbox(clave)
    for posicion in (5, ancho // 2, ancho - 5):
        seccion.tree.event_generate("<Button-1>", x=x + posicion, y=y + alto // 2)
        seccion.tree.event_generate("<ButtonRelease-1>", x=x + posicion, y=y + alto // 2)
        seccion.tree.update()
    assert seccion.tree.selection() == (clave,)
    assert seccion.avisos.llamadas == []
    assert seccion.modificados == []


def test_t9_habilitacion(seccion):
    """RF-5 y RF-7: sin fila, todo deshabilitado; con una fila, todo habilitado."""
    n = len(seccion.esperado["botones"])
    assert _habilitados(seccion) == [False] * n
    _elegir_clave(seccion, seccion.esperado["clave"])
    assert _habilitados(seccion) == [True] * n


# --- Teclado (RF-11, RF-12, RF-15) y datos de Modificar (RF-4) ---

def test_t9_enter_abre_modificar(seccion, visible):
    """RF-11 y RF-4: Enter abre Modificar con los mismos datos que antes; el foco vuelve a la tabla."""
    _elegir_clave(seccion, seccion.esperado["clave"])
    _tecla(seccion, "Return", CODIGO_ENTER)
    seccion.update()
    assert len(seccion.modificados) == 1
    _controlador, datos = seccion.modificados[0]
    assert datos == seccion.esperado["modificar"]
    assert seccion.tree.focus_get() is seccion.tree
    # Al cerrar Modificar se recarga y la misma fila sigue elegida (RF-16).
    assert seccion.tree.selection() == (seccion.esperado["clave"],)


def test_t9_supr_pregunta_baja(seccion, visible):
    """RF-12 y RF-15: Supr pide confirmar la baja; con "No" no cambia nada."""
    seccion.avisos.respuesta_si_no = False
    clave = seccion.esperado["clave"]
    _elegir_clave(seccion, clave)
    _tecla(seccion, "Delete", CODIGO_SUPR)
    assert seccion.avisos.llamadas == [("askyesno", "Confirmar", seccion.esperado["confirmacion"])]
    assert seccion.controlador_falso.bajas == []
    assert seccion.tree.selection() == (clave,)
    assert seccion.tree.focus_get() is seccion.tree


def test_t9_baja_confirmada(seccion):
    """RF-4, RF-17 y RF-31: con "Sí" da de baja, avisa como antes y la fila deja de estar elegida."""
    clave = seccion.esperado["clave"]
    _elegir_clave(seccion, clave)
    seccion.tabla_acciones.botones[-1].invoke()
    assert seccion.controlador_falso.bajas == [int(clave)]
    assert seccion.avisos.nombres() == ["askyesno", "showinfo"]
    assert seccion.avisos.llamadas[1][1:] == ("Éxito", seccion.esperado["exito"])
    assert not seccion.tree.exists(clave)
    assert seccion.tree.selection() == ()


# --- Historial de Pacientes (RF-4) ---

def test_pacientes_historial(pacientes):
    """RF-4: Historial abre el diálogo con el historial; sin historial, el aviso de antes."""
    _elegir_clave(pacientes, "2")
    pacientes.tabla_acciones.botones[1].invoke()
    assert pacientes.historiales == [("Bruno", "Díaz", [{"fecha": "2026-11-01", "diagnostico": "Control"}])]
    _elegir_clave(pacientes, "1")
    pacientes.tabla_acciones.botones[1].invoke()
    assert pacientes.avisos.llamadas == [
        ("showinfo", "Historial Clínico", "Ana Gómez\n\nNo tiene historial médico registrado"),
    ]


# --- Búsqueda en la fila de Crear y Refrescar (RF-22) ---

def _sin_recuadro_de_busqueda(vista):
    """Ningún recuadro con título "Buscar …" en la vista."""
    def recorrer(widget):
        yield widget
        for hijo in widget.winfo_children():
            yield from recorrer(hijo)
    titulos = [w.cget("text") for w in recorrer(vista) if w.winfo_class() == "TLabelframe"]
    return not any(t.startswith("Buscar") for t in titulos)


def test_t9_busqueda_en_la_fila_de_crear(seccion):
    """RF-22: la búsqueda va en el mismo recuadro que Crear y Refrescar, sin recuadro propio."""
    fila = seccion.boton_crear.master
    assert seccion.entry_busqueda.master is fila
    rotulos = [w.cget("text") for w in fila.winfo_children() if w.winfo_class() == "TLabel"]
    assert rotulos == seccion.esperado["rotulos"]
    textos = [w.cget("text") for w in fila.winfo_children() if w.winfo_class() == "TButton"]
    assert "✕ Limpiar" in textos and "🔄 Refrescar" in textos
    assert _sin_recuadro_de_busqueda(seccion)


def test_t9_buscar_y_limpiar(seccion, visible):
    """RF-22: buscar deja solo las coincidencias y Limpiar vuelve a mostrar todo, como antes."""
    total = seccion.tree.get_children()
    texto, encontradas = seccion.esperado["busqueda"]
    seccion.entry_busqueda.insert(0, texto)
    # La tecla soltada solo le llega al campo si tiene el foco.
    seccion.entry_busqueda.focus_force()
    seccion.entry_busqueda.update()
    seccion.entry_busqueda.event_generate("<KeyRelease>", keysym="a")
    seccion.update()
    assert seccion.tree.get_children() == encontradas
    boton_limpiar = next(w for w in seccion.boton_crear.master.winfo_children()
                         if w.winfo_class() == "TButton" and w.cget("text") == "✕ Limpiar")
    boton_limpiar.invoke()
    assert seccion.entry_busqueda.get() == ""
    assert seccion.tree.get_children() == total


# --- Médicos: filtro por especialidad y contador (RF-22, RF-26) ---

def test_medicos_filtro_en_la_fila_y_contador_en_la_barra(medicos):
    """RF-22: el filtro y "↻ Todas" van en la fila de Crear; el contador, a la derecha de la barra."""
    fila = medicos.boton_crear.master
    assert medicos.combo_especialidad.master is fila
    assert any(w.winfo_class() == "TButton" and w.cget("text") == "↻ Todas" for w in fila.winfo_children())
    barra = medicos.tabla_acciones.botones[0].master
    assert medicos.label_contador.master is barra
    assert medicos.label_contador.pack_info()["side"] == "right"
    assert medicos.label_contador.cget("text") == "Mostrando 2 médico(s)"


def test_medicos_filtro_por_especialidad(medicos):
    """RF-22: el filtro por especialidad y "↻ Todas" funcionan como antes."""
    medicos.especialidad_var.set("Clínica")
    medicos.combo_especialidad.event_generate("<<ComboboxSelected>>")
    medicos.update()
    assert medicos.tree.get_children() == ("102",)
    assert medicos.label_contador.cget("text") == "Mostrando 1 de 2 médico(s)"
    boton_todas = next(w for w in medicos.boton_crear.master.winfo_children()
                       if w.winfo_class() == "TButton" and w.cget("text") == "↻ Todas")
    boton_todas.invoke()
    assert len(medicos.tree.get_children()) == 2


def test_medicos_al_mostrar_vuelve_a_todas(medicos):
    """RF-26: si la especialidad elegida se dio de baja, al volver a Médicos el filtro pasa a "Todas"."""
    medicos.especialidad_var.set("Pediatría")
    medicos.combo_especialidad.event_generate("<<ComboboxSelected>>")
    medicos.controlador_falso.especialidades = [e for e in ESPECIALIDADES if e["nombre"] != "Pediatría"]
    medicos.al_mostrar()
    assert medicos.especialidad_var.get() == "Todas"
    assert "Pediatría" not in medicos.combo_especialidad["values"]
    assert len(medicos.tree.get_children()) == 2


# --- Anchos de columna según la escala de la pantalla (app nítida al 150 %) ---

ANCHOS_BASE = {
    "turnos": [50, 140, 140, 60, 120, 90, 120, 90],
    "pacientes": [80, 120, 120, 100, 100, 150],
    "medicos": [70, 100, 100, 90, 140, 90, 180],
    "especialidades": [50, 150, 350],
}


def test_anchos_de_columna_escalados(raiz, turnos, pacientes, medicos, especialidades):
    """Los anchos de columna de las cuatro tablas son los de antes, escalados."""
    for nombre, vista in (("turnos", turnos), ("pacientes", pacientes),
                          ("medicos", medicos), ("especialidades", especialidades)):
        anchos = [vista.tree.column(c, "width") for c in vista.tree["columns"]]
        assert anchos == [escalar(raiz, a) for a in ANCHOS_BASE[nombre]], nombre

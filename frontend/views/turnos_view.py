import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

import ttkbootstrap as tb

from entities.turno import turno_con_acciones
from ..styles.theme import activar_colores_por_estado, activar_fila_bajo_mouse, escalar, etiqueta_estado
from ..widgets.tabla_acciones import Accion, TablaConAcciones
from ..controllers.turno_controller import TurnoController
from ..dialogs.programar_turno_dialog import ProgramarTurnoDialog
from ..dialogs.atender_turno_dialog import AtenderTurnoDialog

# Opciones de los filtros: (valor que pide el controlador, texto de la lista).
FILTROS_FECHA = [
    ("hoy", "📅 Hoy"),
    ("proximos", "📆 Próximos"),
    ("todos", "📋 Todos"),
]
FILTROS_ESTADO = [
    ("todos_estados", "📋 Todos"),
    ("programados", "✓ Programados"),
    ("atendidos", "✅ Atendidos"),
    ("cancelados", "❌ Cancelados"),
    ("inasistencia", "⚠️ Inasistencia"),
]

COLUMNAS = ("ID", "Paciente", "Médico", "Consult.", "Especialidad", "Fecha", "Horario", "Estado")


class TurnosView(ttk.Frame):
    def __init__(self, parent, hoy=date.today):
        """
        `hoy` devuelve la fecha del día; se toma una vez en cada carga de la
        tabla para saber qué turnos tienen acciones. Los tests la fijan.
        """
        super().__init__(parent, padding=12)
        self.ctrl = TurnoController()
        self._hoy = hoy
        # Números de turno (como texto, igual que en la tabla) que admiten
        # Atender, Cancelar turno y No asistió. Se arma en cada carga.
        self._con_acciones = set()

        # Fila superior: botones y los dos filtros en listas de solo lectura (RF-21).
        top_frame = ttk.Frame(self)
        top_frame.pack(fill="x", pady=(0, 10))

        self.boton_programar = tb.Button(top_frame, text="➕ Programar Turno", command=self._programar_turno, bootstyle="primary")
        self.boton_programar.pack(side="left")
        ttk.Button(top_frame, text="🔄 Refrescar", command=self._refresh).pack(side="left", padx=5)

        ttk.Label(top_frame, text="Fecha:").pack(side="left", padx=(15, 5))
        self.combo_fecha = self._crear_filtro(top_frame, FILTROS_FECHA, "📅 Hoy", ancho=12)
        ttk.Label(top_frame, text="Estado:").pack(side="left", padx=(15, 5))
        self.combo_estado = self._crear_filtro(top_frame, FILTROS_ESTADO, "✓ Programados", ancho=15)

        # Tabla de turnos, dentro de su recuadro, con la barra de acciones
        # arriba y la barra de desplazamiento al lado.
        tabla_frame = ttk.LabelFrame(self, text="Turnos")
        tabla_frame.pack(fill="both", expand=True)

        # La barra se crea antes que la tabla: así Tab pasa primero por sus
        # botones y después por la tabla (RF-14).
        barra = ttk.Frame(tabla_frame)
        barra.pack(fill="x", padx=8, pady=(5, 5))

        lista_frame = ttk.Frame(tabla_frame)
        lista_frame.pack(fill="both", expand=True)

        # height es la cantidad de filas que pide al abrir; con 10 la sección
        # entra completa en la pantalla de referencia (1920×1080 al 150 %,
        # RF-23 de la spec 002). Si sobra lugar, la tabla crece.
        self.tree = ttk.Treeview(lista_frame, columns=COLUMNAS, show="headings", height=10)

        anchos = {"ID": 50, "Paciente": 140, "Médico": 140, "Consult.": 60,
                  "Especialidad": 120, "Fecha": 90, "Horario": 120, "Estado": 90}
        centradas = {"ID", "Consult.", "Fecha", "Horario", "Estado"}
        for columna in COLUMNAS:
            self.tree.heading(columna, text=columna)
            # El ancho crece con la escala de la pantalla, como la letra.
            self.tree.column(columna, width=escalar(self, anchos[columna]),
                             anchor="center" if columna in centradas else "w")

        scrollbar = ttk.Scrollbar(lista_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # El texto de cada fila va con el color de su estado (RF-18).
        activar_colores_por_estado(self.tree)
        # Pinta la fila que está bajo el mouse (solo apariencia).
        activar_fila_bajo_mouse(self.tree)

        # Las tres acciones solo valen para un turno con acciones (RF-6).
        con_acciones = lambda fila: str(fila[0]) in self._con_acciones
        self.tabla_acciones = TablaConAcciones(
            self.tree,
            barra,
            [
                Accion("Atender", self._atender_turno, estilo="primary", disponible=con_acciones),
                Accion("Cancelar turno", self._cancelar_turno, estilo="danger", disponible=con_acciones),
                Accion("No asistió", self._marcar_inasistencia, estilo="danger", disponible=con_acciones),
            ],
            principal=0,
            baja=1,
        )

        self._refresh()

    def _crear_filtro(self, padre, opciones, inicial, ancho):
        """Una lista desplegable de solo lectura que recarga la tabla al elegir."""
        combo = ttk.Combobox(padre, values=[texto for _valor, texto in opciones],
                             state="readonly", width=ancho)
        combo.set(inicial)
        combo.pack(side="left")
        combo.bind("<<ComboboxSelected>>", lambda _evento: self._refresh())
        return combo

    @staticmethod
    def _valor_elegido(combo, opciones):
        """El valor que pide el controlador para el texto elegido en `combo`."""
        texto = combo.get()
        return next(valor for valor, texto_opcion in opciones if texto_opcion == texto)

    def _programar_turno(self):
        """Abre el diálogo para programar un nuevo turno"""
        dialog = ProgramarTurnoDialog(self.winfo_toplevel(), self.ctrl)
        self.winfo_toplevel().wait_window(dialog.window)
        self._refresh()

    @staticmethod
    def _datos_de_fila(fila):
        """Arma los datos del turno con los valores de la fila elegida."""
        id_turno, paciente, medico, consultorio, _especialidad, fecha, horario, estado = fila
        return {
            "id": int(id_turno),
            "paciente": paciente,
            "medico": medico,
            "consultorio": consultorio,
            "fecha": fecha,
            "horario": horario,
            "estado": estado,
        }

    def _atender_turno(self, fila):
        """Abre el diálogo para atender el turno"""
        turno_data = self._datos_de_fila(fila)
        dialog = AtenderTurnoDialog(self.winfo_toplevel(), turno_data)
        self.winfo_toplevel().wait_window(dialog.window)
        self._refresh()

    def _cancelar_turno(self, fila):
        """Cancela un turno"""
        turno = self._datos_de_fila(fila)
        if turno["estado"] == "Atendido":
            messagebox.showwarning("Advertencia", "No se puede cancelar un turno ya atendido")
            return

        respuesta = messagebox.askyesno(
            "Confirmar",
            f"¿Deseas cancelar el turno de {turno['paciente']}?"
        )

        if respuesta:
            ok, msg = self.ctrl.cancelar_turno(turno["id"])
            if ok:
                messagebox.showinfo("Éxito", "✓ Turno cancelado correctamente")
            else:
                messagebox.showerror("Error", msg)
            # Recarga también si falló: el turno pudo haber cambiado en la base (RF-9).
            self._refresh()

    def _marcar_inasistencia(self, fila):
        """Marca un turno como inasistencia"""
        turno = self._datos_de_fila(fila)
        if turno["estado"] == "Atendido":
            messagebox.showwarning("Advertencia", "No se puede marcar como inasistencia un turno ya atendido")
            return

        respuesta = messagebox.askyesno(
            "Confirmar",
            f"¿Marcar como 'No Asistió' el turno de {turno['paciente']}?"
        )

        if respuesta:
            ok, msg = self.ctrl.registrar_inasistencia(turno["id"])
            if ok:
                messagebox.showinfo("Éxito", "✓ Turno marcado como inasistencia")
            else:
                messagebox.showerror("Error", msg)
            # Recarga también si falló: el turno pudo haber cambiado en la base (RF-9).
            self._refresh()

    def _refresh(self):
        """Recarga la lista de turnos según los filtros seleccionados"""
        filtro_fecha = self._valor_elegido(self.combo_fecha, FILTROS_FECHA)
        filtro_estado = self._valor_elegido(self.combo_estado, FILTROS_ESTADO)

        turnos = self.ctrl.obtener_turnos_con_doble_filtro(filtro_fecha, filtro_estado)

        # La fecha de hoy se toma una vez por carga: si la app pasa la
        # medianoche abierta, la regla cambia en la siguiente recarga.
        hoy = self._hoy()
        self._con_acciones = set()
        filas = []
        for t in turnos:
            try:
                fecha_turno = date.fromisoformat(str(t['fecha']))
            except (TypeError, ValueError):
                fecha_turno = None
            if turno_con_acciones(t['estado'], fecha_turno, hoy):
                self._con_acciones.add(str(t["id_turno"]))

            especialidad = t.get('especialidad', 'N/A') or 'Sin asignar'
            etiqueta = etiqueta_estado(t["estado"])
            filas.append((
                t["id_turno"],
                (
                    t["id_turno"],
                    t["paciente"],
                    t["medico"],
                    t["consultorio"],
                    especialidad,
                    t["fecha"],
                    f"{t['hora_inicio']} - {t['hora_fin']}",
                    t["estado"],
                ),
                (etiqueta,) if etiqueta else (),
            ))

        self.tabla_acciones.recargar(filas)

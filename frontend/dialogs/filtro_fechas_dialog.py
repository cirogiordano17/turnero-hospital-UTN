import tkinter as tk
from tkinter import ttk, messagebox

import ttkbootstrap as tb
from ttkbootstrap.widgets import DateEntry

from frontend.styles.theme import escalar
from frontend.styles.paleta import FUENTES, PALETA


class FiltrFechasDialog(tk.Toplevel):
    """Diálogo para seleccionar rango de fechas"""

    def __init__(self, parent, callback):
        super().__init__(parent)
        self.callback = callback
        self.title("Filtrar por Fechas")
        self.geometry("{}x{}".format(*escalar(self, (400, 250))))
        self.resizable(False, False)
        # Fondo de la ventana con el color de la paleta (la ventana de Tk
        # clásica usa el gris del sistema si no se le indica otro).
        self.configure(background=PALETA["fondo"])
        self.grab_set()
        self._build_ui()
        # El alto se toma del contenido: con un alto fijo de 250 los botones
        # Generar y Cancelar quedaban fuera de la ventana.
        self.update_idletasks()
        self.geometry(f"{escalar(self, 400)}x{self.winfo_reqheight()}")

    def _build_ui(self):
        frame = ttk.Frame(self, padding=20)
        frame.pack(fill="both", expand=True)

        # Fecha Inicio
        ttk.Label(frame, text="Fecha Inicio:", font=FUENTES["etiqueta"]).pack(anchor="w", pady=(10, 5))
        self.entrada_inicio = self._crear_campo_fecha(frame)
        self.entrada_inicio.pack(anchor="w", pady=(0, 15))

        # Forzar foco correctamente (FIX DEL BUG). El selector de fecha es un
        # recuadro con un campo y un botón: el foco va al campo de texto.
        self.after(150, lambda: self.entrada_inicio.entry.focus_force())

        # Fecha Fin
        ttk.Label(frame, text="Fecha Fin:", font=FUENTES["etiqueta"]).pack(anchor="w", pady=(10, 5))
        self.entrada_fin = self._crear_campo_fecha(frame)
        self.entrada_fin.pack(anchor="w", pady=(0, 20))

        # Botones
        frame_botones = ttk.Frame(frame)
        frame_botones.pack(fill="x", pady=(20, 10))

        # Botón Cancelar: solo cierra, por eso usa el estilo común y no el
        # destructivo.
        btn_cancelar = ttk.Button(
            frame_botones,
            text="Cancelar",
            command=self.destroy,
            width=12,
            cursor="hand2"
        )
        btn_cancelar.pack(side="right", padx=(10, 5), ipadx=10, ipady=5)

        # Botón Generar (acción principal del diálogo)
        btn_generar = tb.Button(
            frame_botones,
            text="Generar",
            command=self._aceptar,
            width=12,
            cursor="hand2",
            bootstyle="primary"
        )
        btn_generar.pack(side="right", padx=(5, 10), ipadx=10, ipady=5)

    def _crear_campo_fecha(self, parent):
        """
        Selector de fecha de ttkbootstrap con el formato aaaa-mm-dd de siempre
        y la semana empezando el lunes, como el calendario anterior.
        """
        campo = DateEntry(
            parent,
            width=12,
            date_format="%Y-%m-%d",
            first_weekday=0,
            bootstyle="primary",
        )
        campo.button.configure(command=lambda: self._abrir_calendario(campo))
        return campo

    def _abrir_calendario(self, campo):
        """
        Abre el calendario del campo. El calendario es una ventana aparte que
        no pertenece a este diálogo; como el diálogo no deja usar otras
        ventanas mientras está abierto (`grab_set`), el calendario no recibía
        los clics. Por eso se suelta ese bloqueo mientras el calendario está
        abierto y se vuelve a poner al cerrarlo.
        """
        self.grab_release()
        try:
            # Lo mismo que hace el botón del campo por defecto.
            campo._on_date_ask()
        finally:
            if self.winfo_exists():
                self.grab_set()

    def _aceptar(self):
        # El selector devuelve fecha y hora (`datetime`); los reportes reciben
        # solo la fecha (`date`), igual que antes de cambiar de selector.
        fecha_inicio = self.entrada_inicio.get_date().date()
        fecha_fin = self.entrada_fin.get_date().date()

        if fecha_inicio > fecha_fin:
            messagebox.showerror("Error", "La fecha de inicio debe ser anterior a la fecha fin")
            return

        self.destroy()
        self.callback(fecha_inicio, fecha_fin)

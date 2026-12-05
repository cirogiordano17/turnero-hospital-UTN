"""Boundary (UI) — Ventana principal y arranque de la aplicación."""
from datetime import date
from tkinter import ttk

import ttkbootstrap as tb

from .views.turnos_view import TurnosView
from .views.pacientes_view import PacientesView
from .views.medicos_view import MedicosView
from .views.especialidades_view import EspecialidadesView
from .views.reportes_view import ReportesView
from .styles.theme import aplicar_tema, escalar

from boundary.persistence.database import Database
from boundary.persistence.notificacion_dao import NotificacionDAO
from boundary.persistence.paciente_dao import PacienteDAO
from boundary.services.email_service import EmailService
from control.gestor_notificacion import GestorNotificacion
from control.scheduler_notificaciones import SchedulerNotificaciones


def _build_scheduler(intervalo_minutos: int = 5) -> SchedulerNotificaciones:
    db = Database()
    gestor = GestorNotificacion(
        NotificacionDAO(db),
        PacienteDAO(db),
        EmailService(),
    )
    return SchedulerNotificaciones(gestor, intervalo_minutos)


def texto_fecha(dia: date) -> str:
    """Fecha en el formato del encabezado: dd/mm/aaaa (RF-7)."""
    return dia.strftime("%d/%m/%Y")


# Tamaño mínimo de la ventana cuando no está maximizada (RF-18).
ANCHO_MINIMO = 1100
ALTO_MINIMO = 640


def tamano_minimo(ancho_pantalla: int, alto_pantalla: int,
                  minimo: tuple[int, int] = (ANCHO_MINIMO, ALTO_MINIMO)) -> tuple[int, int]:
    """
    Tamaño mínimo de la ventana restaurada: `minimo` (1100×640, o esa medida
    escalada con la escala de Windows), salvo que la pantalla sea más chica;
    en ese caso, el tamaño de la pantalla (RF-18).
    """
    return min(minimo[0], ancho_pantalla), min(minimo[1], alto_pantalla)


class MarcoPrincipal(ttk.Frame):
    """
    Contenido de la ventana principal: barra lateral a la izquierda con un
    botón por sección, encabezado arriba con el nombre de la sección activa y
    la fecha de hoy, y debajo la sección activa.

    `secciones` es una lista de (nombre, función que construye la vista
    recibiendo el contenedor). Todas las vistas se construyen al abrir y
    después solo se muestran: así cada una conserva sus filtros y datos al
    volver a ella (RF-6, RNF-2), como pasaba con las pestañas.

    `hoy` devuelve la fecha del día; los tests pasan una fecha fija.
    """

    def __init__(self, parent, secciones, hoy=date.today):
        super().__init__(parent)
        self._hoy = hoy
        self.nombres = [nombre for nombre, _ in secciones]
        self.activa = None

        # Barra lateral: un botón por sección, en el orden recibido (RF-1).
        barra = ttk.Frame(self, style="Lateral.TFrame", padding=(0, 16))
        barra.pack(side="left", fill="y")
        self.botones = []
        for i, nombre in enumerate(self.nombres):
            boton = ttk.Button(
                barra,
                text=nombre,
                style="Lateral.TButton",
                width=16,
                command=lambda i=i: self.mostrar(i),
            )
            boton.pack(fill="x")
            self.botones.append(boton)

        derecha = ttk.Frame(self)
        derecha.pack(side="left", fill="both", expand=True)

        # Encabezado: nombre de la sección a la izquierda, fecha a la derecha.
        encabezado = ttk.Frame(derecha, style="Encabezado.TFrame", padding=(20, 12))
        encabezado.pack(fill="x")
        self.etiqueta_nombre = ttk.Label(encabezado, style="EncabezadoTitulo.TLabel")
        self.etiqueta_nombre.pack(side="left")
        self.etiqueta_fecha = ttk.Label(encabezado, style="EncabezadoFecha.TLabel")
        self.etiqueta_fecha.pack(side="right")
        ttk.Separator(derecha, orient="horizontal").pack(fill="x")

        # Todas las vistas en la misma celda; solo la activa queda ubicada
        # (ver `mostrar`).
        contenedor = ttk.Frame(derecha)
        contenedor.pack(fill="both", expand=True)
        contenedor.rowconfigure(0, weight=1)
        contenedor.columnconfigure(0, weight=1)
        self.vistas = []
        for _, construir in secciones:
            vista = construir(contenedor)
            vista.grid(row=0, column=0, sticky="nsew")
            self.vistas.append(vista)

        # Atajos Alt+1 a Alt+5, atados a la ventana principal y no a toda la
        # app: si el foco está en un diálogo, no cambian de sección.
        self._ventana = self.winfo_toplevel()
        self._atajos = []
        for i in range(len(self.nombres)):
            secuencia = f"<Alt-Key-{i + 1}>"
            funcion = self._ventana.bind(
                secuencia, lambda _evento, i=i: self._por_atajo(i), add="+"
            )
            self._atajos.append((secuencia, funcion))

        self.mostrar(0)  # RF-5: arranca en la primera sección (Turnos).

    def mostrar(self, indice):
        """
        Muestra la sección `indice` sin volver a construirla, la marca como
        activa en la barra lateral y actualiza el encabezado. La fecha se
        vuelve a tomar siempre, así cambia si la app quedó abierta después
        de medianoche (RF-9).
        """
        self.etiqueta_fecha.configure(text=texto_fecha(self._hoy()))
        if indice == self.activa:
            return  # ya está a la vista: no se toca nada más
        # Las otras secciones se sacan de la grilla (siguen construidas y con
        # sus filtros): si solo quedaran tapadas, Tab llevaría el foco a sus
        # botones aunque no se vean (RF-13). `grid` sin opciones vuelve a
        # ubicar la vista con las que tenía.
        for i, vista in enumerate(self.vistas):
            if i == indice:
                vista.grid()
            else:
                vista.grid_remove()
        for i, boton in enumerate(self.botones):
            boton.configure(style="LateralActiva.TButton" if i == indice else "Lateral.TButton")
        self.etiqueta_nombre.configure(text=self.nombres[indice])
        self.activa = indice
        # Si la sección necesita ponerse al día al volver a verla (Médicos
        # recarga su lista de especialidades), se le avisa. Las que no tienen
        # `al_mostrar` no hacen nada (spec 002, RF-26).
        al_mostrar = getattr(self.vistas[indice], "al_mostrar", None)
        if al_mostrar is not None:
            al_mostrar()

    def _por_atajo(self, indice):
        """
        Cambia de sección con el atajo. Devuelve "break" para que Tk no siga
        procesando la tecla y no se escriba nada en el campo con foco (RF-4).
        """
        self.mostrar(indice)
        return "break"

    def destroy(self):
        """Saca los atajos de la ventana antes de destruir el marco."""
        for secuencia, funcion in self._atajos:
            try:
                self._ventana.unbind(secuencia, funcion)
            except Exception:
                pass  # la ventana ya no existe
        self._atajos = []
        super().destroy()


# Secciones de la barra lateral, en el orden de la spec (RF-1).
SECCIONES = [
    ("Turnos", TurnosView),
    ("Pacientes", PacientesView),
    ("Médicos", MedicosView),
    ("Especialidades", EspecialidadesView),
    ("Reportes", ReportesView),
]


def run_app() -> None:
    # Ventana de ttkbootstrap: trae el manejo de estilos que usa el tema.
    # high_dpi=True: la app dibuja en la resolución real de la pantalla, así
    # que con la escala de Windows mayor a 100 % se ve nítida (con False,
    # Windows agranda la imagen de la ventana y se ve borrosa). La letra
    # crece sola; las medidas en píxeles pasan por `escalar` (ADR-003).
    root = tb.Window(title="Turnero Médico – Hospital DAO", high_dpi=True)

    aplicar_tema(root)

    # Abre maximizada (RF-17). Si el usuario la restaura, no se puede achicar
    # por debajo del mínimo (RF-18). Tk da el tamaño de pantalla en píxeles
    # reales, así que el mínimo se escala antes de comparar.
    # Al restaurarla queda en ese mínimo; si no, Tk usa el tamaño que pide
    # el contenido y la ventana puede quedar debajo de la barra de tareas.
    ancho, alto = tamano_minimo(root.winfo_screenwidth(), root.winfo_screenheight(),
                                minimo=escalar(root, (ANCHO_MINIMO, ALTO_MINIMO)))
    root.minsize(ancho, alto)
    root.geometry(f"{ancho}x{alto}")
    root.state("zoomed")

    scheduler = _build_scheduler(intervalo_minutos=5)
    scheduler.iniciar()

    MarcoPrincipal(root, SECCIONES).pack(fill="both", expand=True)

    def on_closing() -> None:
        scheduler.detener()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()

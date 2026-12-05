import tkinter as tk
from tkinter import ttk, messagebox

import ttkbootstrap as tb

from ..styles.theme import activar_fila_bajo_mouse, escalar
from ..widgets.tabla_acciones import Accion, TablaConAcciones
from ..controllers.pacientes_controller import PacientesController
from ..dialogs.crear_paciente_dialog import CrearPacienteDialog
from ..dialogs.modificar_paciente_dialog import ModificarPacienteDialog
from ..dialogs.ver_historial_dialog import VerHistorialDialog


COLUMNAS = ("id", "nombre", "apellido", "telefono", "nacimiento", "direccion")


class PacientesView(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=12)
        self.ctrl = PacientesController()

        # Fila superior: Crear, Refrescar y la búsqueda, sin recuadro propio (RF-22).
        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill="x", pady=(0, 10))

        self.boton_crear = tb.Button(btn_frame, text="➕ Crear Nuevo Paciente", command=self._crear_paciente, bootstyle="primary")
        self.boton_crear.pack(side="left")
        ttk.Button(btn_frame, text="🔄 Refrescar", command=self._refresh).pack(side="left", padx=5)

        ttk.Label(btn_frame, text="Buscar por nombre o ID:").pack(side="left", padx=(15, 0))

        self.entry_busqueda = ttk.Entry(btn_frame, width=30)
        self.entry_busqueda.pack(side="left", padx=(10, 0))
        self.entry_busqueda.bind("<KeyRelease>", lambda e: self._filtrar_pacientes())

        ttk.Button(btn_frame, text="✕ Limpiar", command=self._limpiar_busqueda).pack(side="left", padx=10)

        # Tabla de pacientes, con la barra de acciones arriba.
        tabla_frame = ttk.LabelFrame(self, text="Pacientes Registrados")
        tabla_frame.pack(fill="both", expand=True)

        # La barra se crea antes que la tabla: así Tab pasa primero por sus
        # botones y después por la tabla (RF-14).
        barra = ttk.Frame(tabla_frame)
        barra.pack(fill="x", padx=8, pady=(5, 5))

        lista_frame = ttk.Frame(tabla_frame)
        lista_frame.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(lista_frame, columns=COLUMNAS, show="headings", height=14)

        headers = [
            ("id", "Nro Paciente", 80),
            ("nombre", "Nombre", 120),
            ("apellido", "Apellido", 120),
            ("telefono", "Teléfono", 100),
            ("nacimiento", "Nacimiento", 100),
            ("direccion", "Dirección", 150),
        ]

        for col, text, width in headers:
            self.tree.heading(col, text=text)
            # El ancho crece con la escala de la pantalla, como la letra.
            self.tree.column(col, width=escalar(self, width))

        scrollbar = ttk.Scrollbar(lista_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Pinta la fila que está bajo el mouse (solo apariencia).
        activar_fila_bajo_mouse(self.tree)

        self.tabla_acciones = TablaConAcciones(
            self.tree,
            barra,
            [
                Accion("Modificar", self._modificar_paciente, estilo="primary"),
                Accion("Historial", self._ver_historial_paciente),
                Accion("Dar de baja", self._dar_de_baja_paciente, estilo="danger"),
            ],
            principal=0,
            baja=2,
        )

        # Almacenar todos los pacientes
        self.todos_pacientes = []
        self.pacientes_filtrados = []

        self._refresh()

    def _crear_paciente(self):
        """Abre el diálogo para crear un nuevo paciente"""
        dialog = CrearPacienteDialog(self.winfo_toplevel(), self.ctrl)
        self.winfo_toplevel().wait_window(dialog.window)
        self._refresh()
    
    def _limpiar_busqueda(self):
        """Limpia el campo de búsqueda"""
        self.entry_busqueda.delete(0, tk.END)
        self._refresh()
    
    def _filtrar_pacientes(self):
        """Filtra los pacientes según el texto de búsqueda"""
        texto_busqueda = self.entry_busqueda.get().lower().strip()
        
        if not texto_busqueda:
            self.pacientes_filtrados = self.todos_pacientes
        else:
            self.pacientes_filtrados = [
                p for p in self.todos_pacientes
                if (texto_busqueda in f"{p['nombre']} {p['apellido']}".lower() or
                    texto_busqueda in str(p['id']))
            ]
        
        self._repoblar_tabla()
    
    def _repoblar_tabla(self):
        """Repuebla la tabla con los pacientes filtrados; la fila elegida se conserva si sigue (RF-16)."""
        self.tabla_acciones.recargar([
            (p["id"], (p["id"], p["nombre"], p["apellido"], p["telefono"], p["nacimiento"], p["direccion"]), ())
            for p in self.pacientes_filtrados
        ])

    @staticmethod
    def _datos_de_fila(fila):
        """Arma los datos del paciente con los valores de la fila elegida."""
        id_paciente, nombre, apellido, telefono, nacimiento, direccion = fila
        return {
            "id_paciente": int(id_paciente),
            "nombre": nombre,
            "apellido": apellido,
            "telefono": telefono,
            "nacimiento": nacimiento,
            "direccion": direccion,
        }

    def _modificar_paciente(self, fila):
        """Abre el diálogo para modificar el paciente"""
        paciente_data = self._datos_de_fila(fila)
        dialog = ModificarPacienteDialog(self.winfo_toplevel(), self.ctrl, paciente_data)
        self.winfo_toplevel().wait_window(dialog.window)
        self._refresh()

    def _ver_historial_paciente(self, fila):
        """Abre el diálogo para ver el historial del paciente"""
        paciente = self._datos_de_fila(fila)
        id_paciente, nombre, apellido = paciente["id_paciente"], paciente["nombre"], paciente["apellido"]
        historial = self.ctrl.obtener_historial(id_paciente)
        
        if not historial:
            messagebox.showinfo("Historial Clínico", f"{nombre} {apellido}\n\nNo tiene historial médico registrado")
            return
        
        dialog = VerHistorialDialog(self.winfo_toplevel(), nombre, apellido, historial)
        self.winfo_toplevel().wait_window(dialog.window)
    
    def _dar_de_baja_paciente(self, fila):
        """Da de baja un paciente"""
        paciente = self._datos_de_fila(fila)
        id_paciente, nombre, apellido = paciente["id_paciente"], paciente["nombre"], paciente["apellido"]
        respuesta = messagebox.askyesno(
            "Confirmar",
            f"¿Deseas dar de baja a {nombre} {apellido}?"
        )
        
        if respuesta:
            try:
                self.ctrl.dar_de_baja_paciente(id_paciente)
                messagebox.showinfo("Éxito", f"{nombre} {apellido} ha sido dado de baja")
                self._refresh()
            except Exception as e:
                messagebox.showerror("Error", f"Error al dar de baja: {str(e)}")
    
    def _refresh(self):
        """Recarga la lista de pacientes"""
        try:
            self.todos_pacientes = self.ctrl.obtener_pacientes()
            self._filtrar_pacientes()
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar pacientes: {str(e)}")

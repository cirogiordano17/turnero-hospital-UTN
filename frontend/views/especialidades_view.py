import tkinter as tk
from tkinter import ttk, messagebox

import ttkbootstrap as tb

from ..styles.theme import activar_fila_bajo_mouse, escalar
from ..widgets.tabla_acciones import Accion, TablaConAcciones
from ..controllers.especialidades_controller import EspecialidadesController
from ..dialogs.crear_especialidad_dialog import CrearEspecialidadDialog
from ..dialogs.modificar_especialidad_dialog import ModificarEspecialidadDialog


COLUMNAS = ("id", "nombre", "descripcion")


class EspecialidadesView(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=12)
        self.ctrl = EspecialidadesController()

        # Fila superior: Crear, Refrescar y la búsqueda, sin recuadro propio (RF-22).
        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill="x", pady=(0, 10))

        self.boton_crear = tb.Button(btn_frame, text="➕ Crear Nueva Especialidad", command=self._crear_especialidad, bootstyle="primary")
        self.boton_crear.pack(side="left")
        ttk.Button(btn_frame, text="🔄 Refrescar", command=self._refresh).pack(side="left", padx=5)

        ttk.Label(btn_frame, text="Buscar por nombre:").pack(side="left", padx=(15, 0))

        self.entry_busqueda = ttk.Entry(btn_frame, width=30)
        self.entry_busqueda.pack(side="left", padx=(10, 0))
        self.entry_busqueda.bind("<KeyRelease>", lambda e: self._filtrar_especialidades())

        ttk.Button(btn_frame, text="✕ Limpiar", command=self._limpiar_busqueda).pack(side="left", padx=10)

        # Tabla de especialidades, con la barra de acciones arriba.
        tabla_frame = ttk.LabelFrame(self, text="Especialidades Registradas")
        tabla_frame.pack(fill="both", expand=True)

        # La barra se crea antes que la tabla: así Tab pasa primero por sus
        # botones y después por la tabla (RF-14).
        barra = ttk.Frame(tabla_frame)
        barra.pack(fill="x", padx=8, pady=(5, 5))

        lista_frame = ttk.Frame(tabla_frame)
        lista_frame.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(lista_frame, columns=COLUMNAS, show="headings", height=14)

        headers = [
            ("id", "ID", 50),
            ("nombre", "Nombre", 150),
            ("descripcion", "Descripción", 350),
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
                Accion("Modificar", self._modificar_especialidad, estilo="primary"),
                Accion("Dar de baja", self._dar_de_baja_especialidad, estilo="danger"),
            ],
            principal=0,
            baja=1,
        )

        # Almacenar todas las especialidades
        self.todas_especialidades = []
        self.especialidades_filtradas = []

        self._refresh()

    def _crear_especialidad(self):
        """Abre el diálogo para crear una nueva especialidad"""
        dialog = CrearEspecialidadDialog(self.winfo_toplevel(), self.ctrl)
        self.winfo_toplevel().wait_window(dialog.window)
        self._refresh()
    
    def _limpiar_busqueda(self):
        """Limpia el campo de búsqueda"""
        self.entry_busqueda.delete(0, tk.END)
        self._refresh()
    
    def _filtrar_especialidades(self):
        """Filtra las especialidades según el texto de búsqueda"""
        texto_busqueda = self.entry_busqueda.get().lower().strip()
        
        if not texto_busqueda:
            self.especialidades_filtradas = self.todas_especialidades
        else:
            self.especialidades_filtradas = [
                e for e in self.todas_especialidades
                if texto_busqueda in e['nombre'].lower()
            ]
        
        self._repoblar_tabla()
    
    def _repoblar_tabla(self):
        """Repuebla la tabla con las especialidades filtradas; la fila elegida se conserva si sigue (RF-16)."""
        self.tabla_acciones.recargar([
            (e["id"], (e["id"], e["nombre"], e["descripcion"]), ())
            for e in self.especialidades_filtradas
        ])

    @staticmethod
    def _datos_de_fila(fila):
        """Arma los datos de la especialidad con los valores de la fila elegida."""
        id_especialidad, nombre, descripcion = fila
        return {"id": int(id_especialidad), "nombre": nombre, "descripcion": descripcion}

    def _modificar_especialidad(self, fila):
        """Abre el diálogo para modificar la especialidad"""
        especialidad_data = self._datos_de_fila(fila)
        dialog = ModificarEspecialidadDialog(self.winfo_toplevel(), self.ctrl, especialidad_data)
        self.winfo_toplevel().wait_window(dialog.window)
        self._refresh()

    def _dar_de_baja_especialidad(self, fila):
        """Da de baja la especialidad (queda en la base como inactiva), con confirmación."""
        especialidad = self._datos_de_fila(fila)
        id_especialidad, nombre = especialidad["id"], especialidad["nombre"]
        respuesta = messagebox.askyesno(
            "Confirmar",
            f"¿Deseas dar de baja la especialidad '{nombre}'?"
        )
        
        if respuesta:
            ok, msg = self.ctrl.dar_de_baja(id_especialidad)
            if ok:
                messagebox.showinfo("Éxito", f"✓ Especialidad '{nombre}' dada de baja correctamente")
                self._refresh()
            else:
                messagebox.showerror("Error", msg)
    
    def _refresh(self):
        """Recarga la lista de especialidades"""
        self.todas_especialidades = self.ctrl.listar()
        self.especialidades_filtradas = self.todas_especialidades
        self.entry_busqueda.delete(0, tk.END)
        self._repoblar_tabla()

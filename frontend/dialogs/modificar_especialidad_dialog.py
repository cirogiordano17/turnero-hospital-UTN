import tkinter as tk
from tkinter import ttk, messagebox

import ttkbootstrap as tb

from frontend.styles.paleta import FUENTES, PALETA
from frontend.styles.theme import OPCIONES_TEXTO_MULTILINEA, escalar


class ModificarEspecialidadDialog:
    def __init__(self, parent, controller, especialidad_data):
        self.controller = controller
        self.especialidad_data = especialidad_data
        self.window = tk.Toplevel(parent)
        self.window.title("Modificar Especialidad")
        self.window.geometry("{}x{}".format(*escalar(self.window, (550, 450))))
        self.window.resizable(False, False)
        # Fondo de la ventana con el color de la paleta (la ventana de Tk
        # clásica usa el gris del sistema si no se le indica otro).
        self.window.configure(background=PALETA["fondo"])
        
        # Container principal con padding
        container = ttk.Frame(self.window, padding=15)
        container.pack(fill="both", expand=True)
        
        # Título
        titulo = ttk.Label(
            container,
            text=f"Modificar Especialidad: {especialidad_data['nombre']}",
            font=FUENTES["titulo_recuadro"]
        )
        titulo.pack(pady=(0, 20))
        
        # Form frame
        form_frame = ttk.LabelFrame(container, text="Datos de la Especialidad", padding=15)
        form_frame.pack(fill="both", expand=True, pady=(0, 15))
        
        # ID (NO EDITABLE)
        ttk.Label(form_frame, text="ID Especialidad:", font=FUENTES["etiqueta"]).grid(row=0, column=0, sticky="w", pady=10, padx=(0, 15))
        id_label = ttk.Label(form_frame, text=str(especialidad_data['id']), font=FUENTES["texto"])
        id_label.grid(row=0, column=1, sticky="w", pady=10, padx=(0, 0))
        
        # Nombre
        ttk.Label(form_frame, text="Nombre:", font=FUENTES["texto"]).grid(row=1, column=0, sticky="w", pady=10, padx=(0, 15))
        self.entry_nombre = ttk.Entry(form_frame, width=30, font=FUENTES["texto"])
        self.entry_nombre.insert(0, especialidad_data['nombre'])
        self.entry_nombre.grid(row=1, column=1, sticky="ew", padx=(0, 0), pady=10)
        
        # Descripción
        ttk.Label(form_frame, text="Descripción:", font=FUENTES["texto"]).grid(row=2, column=0, sticky="nw", pady=10, padx=(0, 15))
        self.text_descripcion = tk.Text(form_frame, height=6, width=30, **OPCIONES_TEXTO_MULTILINEA)
        self.text_descripcion.insert("1.0", especialidad_data['descripcion'])
        self.text_descripcion.grid(row=2, column=1, sticky="ew", padx=(0, 0), pady=10)
        
        form_frame.columnconfigure(1, weight=1)
        
        # Frame de botones
        btn_frame = ttk.Frame(container)
        btn_frame.pack(fill="x", side="bottom", expand=False, pady=(10, 0))
        
        btn_frame.columnconfigure(0, weight=1)
        
        ttk.Button(btn_frame, text="Cancelar", command=self.window.destroy).grid(row=0, column=1, padx=5, sticky="e")
        tb.Button(btn_frame, text="✓ Guardar Cambios", command=self._modificar_especialidad, bootstyle="primary").grid(row=0, column=2, padx=5, sticky="e")
    
    def _modificar_especialidad(self):
        """Valida y modifica la especialidad"""
        nombre = self.entry_nombre.get().strip()
        descripcion = self.text_descripcion.get("1.0", tk.END).strip()
        
        # Validaciones
        if not nombre:
            messagebox.showwarning("Advertencia", "El nombre es obligatorio")
            return
        
        if not descripcion:
            messagebox.showwarning("Advertencia", "La descripción es obligatoria")
            return
        
        # Modificar especialidad
        ok, msg = self.controller.modificar(self.especialidad_data['id'], nombre, descripcion)
        
        if ok:
            messagebox.showinfo("Éxito", "✓ Especialidad modificada exitosamente")
            self.window.destroy()
        else:
            messagebox.showerror("Error", msg)

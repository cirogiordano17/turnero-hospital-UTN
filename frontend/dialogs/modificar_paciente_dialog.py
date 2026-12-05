import tkinter as tk
from tkinter import ttk, messagebox
import sys, os
BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE not in sys.path:
    sys.path.insert(0, BASE)
import ttkbootstrap as tb

from frontend.styles.paleta import FUENTES, PALETA
from frontend.styles.theme import OPCIONES_TEXTO_MULTILINEA, escalar
from frontend.widgets.scrollable_frame import ScrollableFrame


class ModificarPacienteDialog:
    def __init__(self, parent, controller, paciente_data):
        self.controller = controller
        self.paciente_data = paciente_data
        self.window = tk.Toplevel(parent)
        self.window.title("Modificar Paciente")
        sw, sh = self.window.winfo_screenwidth(), self.window.winfo_screenheight()
        w, h = min(escalar(self.window, 600), int(sw * 0.9)), min(escalar(self.window, 560), int(sh * 0.85))
        self.window.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")
        self.window.resizable(True, True)
        self.window.minsize(*escalar(self.window, (480, 400)))
        # Fondo de la ventana con el color de la paleta (la ventana de Tk
        # clásica usa el gris del sistema si no se le indica otro).
        self.window.configure(background=PALETA["fondo"])

        container = ttk.Frame(self.window, padding=15)
        container.pack(fill="both", expand=True)

        ttk.Label(
            container,
            text=f"Modificar Paciente: {paciente_data['nombre']} {paciente_data['apellido']}",
            font=FUENTES["titulo_recuadro"]
        ).pack(pady=(0, 10))

        btn_frame = ttk.Frame(container)
        btn_frame.pack(fill="x", side="bottom", pady=(10, 0))
        btn_frame.columnconfigure(0, weight=1)
        ttk.Button(btn_frame, text="Cancelar", command=self.window.destroy).grid(row=0, column=1, padx=5, sticky="e")
        tb.Button(btn_frame, text="✓ Guardar Cambios", command=self._modificar_paciente, bootstyle="primary").grid(row=0, column=2, padx=5, sticky="e")

        scroll = ScrollableFrame(container)
        scroll.pack(fill="both", expand=True)
        form_frame = ttk.LabelFrame(scroll.inner, text="Datos del Paciente", padding=15)
        form_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # ID Paciente (NO EDITABLE) - usando Label en lugar de Entry
        id_label_title = ttk.Label(form_frame, text="ID Paciente:", font=FUENTES["etiqueta"])
        id_label_title.grid(row=0, column=0, sticky="w", pady=10, padx=(0, 15))
        
        id_value_label = ttk.Label(form_frame, text=str(paciente_data['id_paciente']), font=FUENTES["texto"])
        id_value_label.grid(row=0, column=1, sticky="w", pady=10, padx=(0, 0))
        
        # Nombre
        ttk.Label(form_frame, text="Nombre:", font=FUENTES["texto"]).grid(row=1, column=0, sticky="w", pady=10, padx=(0, 15))
        self.entry_nombre = ttk.Entry(form_frame, width=30, font=FUENTES["texto"])
        self.entry_nombre.insert(0, paciente_data['nombre'])
        self.entry_nombre.grid(row=1, column=1, sticky="ew", padx=(0, 0), pady=10)
        
        # Apellido
        ttk.Label(form_frame, text="Apellido:", font=FUENTES["texto"]).grid(row=2, column=0, sticky="w", pady=10, padx=(0, 15))
        self.entry_apellido = ttk.Entry(form_frame, width=30, font=FUENTES["texto"])
        self.entry_apellido.insert(0, paciente_data['apellido'])
        self.entry_apellido.grid(row=2, column=1, sticky="ew", padx=(0, 0), pady=10)
        
        # Teléfono
        ttk.Label(form_frame, text="Teléfono:", font=FUENTES["texto"]).grid(row=3, column=0, sticky="w", pady=10, padx=(0, 15))
        self.entry_telefono = ttk.Entry(form_frame, width=30, font=FUENTES["texto"])
        self.entry_telefono.insert(0, paciente_data['telefono'])
        self.entry_telefono.grid(row=3, column=1, sticky="ew", padx=(0, 0), pady=10)
        
        # Fecha de Nacimiento
        ttk.Label(form_frame, text="Fecha Nacimiento\n(YYYY-MM-DD):", font=FUENTES["texto"]).grid(row=4, column=0, sticky="nw", pady=10, padx=(0, 15))
        self.entry_nacimiento = ttk.Entry(form_frame, width=30, font=FUENTES["texto"])
        self.entry_nacimiento.insert(0, paciente_data['nacimiento'])
        self.entry_nacimiento.grid(row=4, column=1, sticky="ew", padx=(0, 0), pady=10)
        
        # Dirección
        ttk.Label(form_frame, text="Dirección:", font=FUENTES["texto"]).grid(row=5, column=0, sticky="nw", pady=10, padx=(0, 15))
        self.text_direccion = tk.Text(form_frame, height=4, width=30, **OPCIONES_TEXTO_MULTILINEA)
        self.text_direccion.insert("1.0", paciente_data['direccion'])
        self.text_direccion.grid(row=5, column=1, sticky="ew", padx=(0, 0), pady=10)
        
        form_frame.columnconfigure(1, weight=1)
    
    def _modificar_paciente(self):
        """Valida y modifica el paciente"""
        nombre = self.entry_nombre.get().strip()
        apellido = self.entry_apellido.get().strip()
        telefono = self.entry_telefono.get().strip()
        nacimiento = self.entry_nacimiento.get().strip()
        direccion = self.text_direccion.get("1.0", tk.END).strip()
        
        # Validaciones
        if not nombre:
            messagebox.showwarning("Advertencia", "El nombre es obligatorio")
            return
        
        if not apellido:
            messagebox.showwarning("Advertencia", "El apellido es obligatorio")
            return
        
        if not nacimiento:
            messagebox.showwarning("Advertencia", "La fecha de nacimiento es obligatoria")
            return
        
        if not direccion:
            messagebox.showwarning("Advertencia", "La dirección es obligatoria")
            return
        
        # Modificar paciente
        ok, msg = self.controller.modificar(
            self.paciente_data['id_paciente'],
            nombre,
            apellido,
            telefono,
            nacimiento,
            direccion
        )
        
        if ok:
            messagebox.showinfo("Éxito", "✓ Paciente modificado exitosamente")
            self.window.destroy()
        else:
            messagebox.showerror("Error", msg)

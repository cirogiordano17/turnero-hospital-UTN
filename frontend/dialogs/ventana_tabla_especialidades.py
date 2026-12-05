import tkinter as tk
from tkinter import ttk

from frontend.styles.paleta import FUENTES, PALETA
from frontend.styles.theme import activar_fila_bajo_mouse, escalar

class VentanaTablaEspecialidades(tk.Toplevel):
    def __init__(self, parent, datos, fecha_inicio, fecha_fin):
        super().__init__(parent)
        self.title("Turnos por especialidad")
        self.geometry("{}x{}".format(*escalar(self, (1000, 550))))
        # Fondo de la ventana con el color de la paleta (la ventana de Tk
        # clásica usa el gris del sistema si no se le indica otro).
        self.configure(background=PALETA["fondo"])

        titulo = ttk.Label(
            self,
            text=f"Cantidad de turnos por especialidad – {fecha_inicio} a {fecha_fin}",
            font=FUENTES["titulo_recuadro"]
        )
        titulo.pack(pady=15)

        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        cols = ["Especialidad", "Total", "Atendidos", "Inasist.", "Cancelados", "Programados"]
        tree = ttk.Treeview(frame, columns=cols, show="headings")
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=escalar(self, 150))

        for fila in datos:
            tree.insert("", "end", values=(
                fila["especialidad"],
                fila["total"],
                fila["atendidos"],
                fila["inasistencias"],
                fila["cancelados"],
                fila["programados"],
            ))

        tree.pack(fill="both", expand=True)
        activar_fila_bajo_mouse(tree)

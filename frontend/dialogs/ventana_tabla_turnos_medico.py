import tkinter as tk
from tkinter import ttk

from frontend.styles.paleta import FUENTES, PALETA
from frontend.styles.theme import activar_fila_bajo_mouse, escalar


class VentanaTablaTurnosMedico(tk.Toplevel):
    def __init__(self, parent, datos, fecha_inicio, fecha_fin):
        super().__init__(parent)
        self.title("Listado de turnos por médico")
        self.geometry("{}x{}".format(*escalar(self, (1200, 600))))
        # Fondo de la ventana con el color de la paleta (la ventana de Tk
        # clásica usa el gris del sistema si no se le indica otro).
        self.configure(background=PALETA["fondo"])

        # Título
        titulo = ttk.Label(
            self,
            text=f"Listado de turnos por médico — {fecha_inicio} a {fecha_fin}",
            font=FUENTES["titulo_recuadro"]
        )
        titulo.pack(pady=15)

        # Frame para la tabla
        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Definir columnas
        cols = ("medico", "especialidad", "fecha", "horario", "paciente", "estado")
        tree = ttk.Treeview(frame, columns=cols, show="headings", height=20)

        # Configurar encabezados y anchos
        headers = [
            ("medico", "Médico", 200),
            ("especialidad", "Especialidad", 180),
            ("fecha", "Fecha", 100),
            ("horario", "Horario", 130),
            ("paciente", "Paciente", 200),
            ("estado", "Estado", 120)
        ]

        for col, text, width in headers:
            tree.heading(col, text=text)
            tree.column(col, width=escalar(self, width), anchor="center" if col != "medico" else "w")

        # Scrollbar
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        activar_fila_bajo_mouse(tree)

        # Cargar datos y calcular totales
        total_turnos = 0
        totales_por_estado = {
            'Programado': 0,
            'Atendido': 0,
            'Cancelado': 0,
            'Inasistencia': 0
        }

        for fila in datos:
            horario = f"{str(fila['hora_inicio'])[:5]} - {str(fila['hora_fin'])[:5]}"
            
            tree.insert("", "end", values=(
                fila["medico"],
                fila["especialidad"],
                fila["fecha"],
                horario,
                fila["paciente"],
                fila["estado"]
            ))
            
            total_turnos += 1
            estado = fila["estado"]
            if estado in totales_por_estado:
                totales_por_estado[estado] += 1

        # Frame de totales
        footer = ttk.Frame(self)
        footer.pack(fill="x", padx=10, pady=(0, 10))

        # Texto de totales
        texto_totales = (
            f"Total de turnos: {total_turnos}  |  "
            f"Atendidos: {totales_por_estado['Atendido']}  |  "
            f"Programados: {totales_por_estado['Programado']}  |  "
            f"Cancelados: {totales_por_estado['Cancelado']}  |  "
            f"Inasistencias: {totales_por_estado['Inasistencia']}"
        )

        ttk.Label(
            footer,
            text=texto_totales,
            font=FUENTES["etiqueta"]
        ).pack(side="left")

        # Botón cerrar
        ttk.Button(footer, text="Cerrar", command=self.destroy).pack(side="right")
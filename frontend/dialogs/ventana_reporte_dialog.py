import tkinter as tk
from tkinter import ttk

from frontend.styles.paleta import FUENTES, PALETA
from frontend.styles.theme import OPCIONES_TEXTO_MULTILINEA, escalar


class VentanaReporteDialog(tk.Toplevel):
    """Ventana para mostrar el reporte de pacientes atendidos"""
    
    def __init__(self, parent, reporte, fecha_inicio, fecha_fin):
        super().__init__(parent)
        self.reporte = reporte
        self.fecha_inicio = fecha_inicio
        self.fecha_fin = fecha_fin
        self.title("Reporte de Pacientes Atendidos")
        # Escalado al 150 %, 700 de alto pasa el alto de la pantalla: se
        # limita como en los demás diálogos (el contenido tiene desplazamiento).
        ancho, alto = escalar(self, (700, 700))
        self.geometry(f"{ancho}x{min(alto, int(self.winfo_screenheight() * 0.85))}")
        # Fondo de la ventana con el color de la paleta (la ventana de Tk
        # clásica usa el gris del sistema si no se le indica otro).
        self.configure(background=PALETA["fondo"])
        self._build_ui()

    def _build_ui(self):
        # Frame principal con padding
        main_frame = ttk.Frame(self, padding=10)
        main_frame.pack(fill="both", expand=True)
        
        # Canvas con scroll
        canvas = tk.Canvas(main_frame, bg=PALETA["fondo"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        frame = ttk.Frame(canvas, padding=20)

        frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Verificar si es un reporte de texto simple o estructurado
        if 'texto' in self.reporte:
            # Reporte de texto simple
            self._agregar_titulo_simple(frame)
            self._agregar_texto_reporte(frame, self.reporte['texto'])
        else:
            # Reporte estructurado (pacientes atendidos)
            self._agregar_titulo(frame)
            self._agregar_total(frame)
            
            # Sección: Resumen por Especialidad y Médico
            resumen_frame = tk.LabelFrame(
                frame, 
                text="📊 Resumen General",
                font=FUENTES["titulo_recuadro"],
                fg=PALETA["texto"],
                bg=PALETA["superficie"],
                relief=tk.GROOVE,
                bd=2,
                padx=10,
                pady=10
            )
            resumen_frame.pack(fill="x", pady=(0, 15), padx=10)
            
            self._agregar_seccion(resumen_frame, "📋 Pacientes por Especialidad", self.reporte.get('por_especialidad', {}))
            self._agregar_seccion(resumen_frame, "👨‍⚕️ Pacientes por Médico", self.reporte.get('por_medico', {}))
            
            # Sección: Detalle por Fechas
            self._agregar_detalle_fechas(frame)

        canvas.pack(side="left", fill="both", expand=True, padx=(0, 5))
        scrollbar.pack(side="right", fill="y")

        # Botón cerrar: solo cierra la ventana, usa el estilo común del tema.
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill="x", pady=(10, 0))
        
        btn_cerrar = ttk.Button(
            btn_frame,
            text="Cerrar",
            command=self.destroy,
            width=15,
            cursor="hand2"
        )
        btn_cerrar.pack(side="right", padx=10)

    def _agregar_titulo_simple(self, parent):
        """Título simple para reportes de texto"""
        titulo_frame = tk.Frame(parent, bg=PALETA["barra_lateral"], relief=tk.RAISED, bd=2)
        titulo_frame.pack(fill="x", pady=(0, 20), padx=10)
        
        titulo = tk.Label(
            titulo_frame,
            text="📊 Reporte",
            font=FUENTES["titulo_encabezado"],
            fg=PALETA["blanco"],
            bg=PALETA["barra_lateral"]
        )
        titulo.pack(pady=10)
        
        if self.fecha_inicio and self.fecha_fin:
            subtitulo = tk.Label(
                titulo_frame,
                text=f"Período: {self.fecha_inicio} a {self.fecha_fin}",
                font=FUENTES["texto"],
                fg=PALETA["texto_lateral"],
                bg=PALETA["barra_lateral"]
            )
            subtitulo.pack(pady=(0, 10))
    
    def _agregar_texto_reporte(self, parent, texto):
        """Agrega texto del reporte en formato simple"""
        texto_frame = tk.Frame(parent, bg=PALETA["superficie"], relief=tk.GROOVE, bd=1)
        texto_frame.pack(fill="both", expand=True, padx=10, pady=(0, 15))
        
        # Text widget con scroll
        # Colores y letra de los campos de varias líneas, tomados del tema.
        text_widget = tk.Text(
            texto_frame,
            wrap=tk.WORD,
            padx=15,
            pady=15,
            **OPCIONES_TEXTO_MULTILINEA
        )
        text_widget.insert("1.0", texto)
        text_widget.config(state=tk.DISABLED)
        
        scrollbar_text = ttk.Scrollbar(texto_frame, orient="vertical", command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar_text.set)
        
        text_widget.pack(side="left", fill="both", expand=True)
        scrollbar_text.pack(side="right", fill="y")
    
    def _agregar_titulo(self, parent):
        # Frame para el título con fondo
        titulo_frame = tk.Frame(parent, bg=PALETA["barra_lateral"], relief=tk.RAISED, bd=2)
        titulo_frame.pack(fill="x", pady=(0, 20), padx=10)
        
        titulo = tk.Label(
            titulo_frame,
            text=f"📊 Reporte de Pacientes Atendidos",
            font=FUENTES["titulo_encabezado"],
            fg=PALETA["blanco"],
            bg=PALETA["barra_lateral"]
        )
        titulo.pack(pady=10)
        
        subtitulo = tk.Label(
            titulo_frame,
            text=f"Período: {self.fecha_inicio} a {self.fecha_fin}",
            font=FUENTES["texto"],
            fg=PALETA["texto_lateral"],
            bg=PALETA["barra_lateral"]
        )
        subtitulo.pack(pady=(0, 10))

    def _agregar_total(self, parent):
        # Frame para el total con estilo destacado
        total_frame = tk.Frame(parent, bg=PALETA["principal"], relief=tk.RAISED, bd=2)
        total_frame.pack(fill="x", pady=(0, 20), padx=10)
        
        total_label = tk.Label(
            total_frame,
            text=f"Total General: {self.reporte['total_general']} pacientes únicos",
            font=FUENTES["titulo_recuadro"],
            fg=PALETA["blanco"],
            bg=PALETA["principal"]
        )
        total_label.pack(pady=12)

    def _agregar_seccion(self, parent, titulo, datos):
        # Título de la subsección
        titulo_label = tk.Label(
            parent,
            text=titulo,
            font=FUENTES["etiqueta"],
            fg=PALETA["texto"],
            bg=PALETA["superficie"],
            anchor="w"
        )
        titulo_label.pack(fill="x", padx=10, pady=(10, 5))
        
        # Separador visual
        separator = tk.Frame(parent, height=2, bg=PALETA["bordes"])
        separator.pack(fill="x", padx=10, pady=(0, 8))
        
        # Contenido
        contenido_frame = tk.Frame(parent, bg=PALETA["superficie"])
        contenido_frame.pack(fill="x", padx=20, pady=(0, 10))
        
        if datos:
            for clave, valor in sorted(datos.items()):
                item_frame = tk.Frame(contenido_frame, bg=PALETA["superficie"])
                item_frame.pack(fill="x", pady=2)
                
                tk.Label(
                    item_frame,
                    text="•",
                    font=FUENTES["texto"],
                    fg=PALETA["texto_secundario"],
                    bg=PALETA["superficie"]
                ).pack(side="left", padx=(0, 8))
                
                tk.Label(
                    item_frame,
                    text=f"{clave}:",
                    font=FUENTES["texto"],
                    fg=PALETA["texto"],
                    bg=PALETA["superficie"],
                    width=30,
                    anchor="w"
                ).pack(side="left", padx=(0, 5))
                
                tk.Label(
                    item_frame,
                    text=f"{valor} pacientes",
                    font=FUENTES["etiqueta"],
                    fg=PALETA["texto"],
                    bg=PALETA["superficie"]
                ).pack(side="left")
        else:
            tk.Label(
                contenido_frame,
                text="Sin datos disponibles",
                font=FUENTES["texto"],
                fg=PALETA["texto_secundario"],
                bg=PALETA["superficie"]
            ).pack(anchor="w", pady=5)

    def _agregar_detalle_fechas(self, parent):
        # LabelFrame para la sección de detalles
        seccion_frame = tk.LabelFrame(
            parent,
            text="📅 Detalle por Fecha",
            font=FUENTES["titulo_recuadro"],
            fg=PALETA["texto"],
            bg=PALETA["superficie"],
            relief=tk.GROOVE,
            bd=2,
            padx=10,
            pady=10
        )
        seccion_frame.pack(fill="x", pady=(0, 15), padx=10)
        
        if self.reporte.get('por_fecha'):
            for fecha, datos in sorted(self.reporte['por_fecha'].items(), reverse=True):
                # Frame para cada fecha
                fecha_frame = tk.Frame(seccion_frame, bg=PALETA["fondo"], relief=tk.SOLID, bd=1)
                fecha_frame.pack(fill="x", pady=5, padx=5)
                
                # Header de la fecha con total
                header_frame = tk.Frame(fecha_frame, bg=PALETA["principal"])
                header_frame.pack(fill="x")
                
                fecha_label = tk.Label(
                    header_frame,
                    text=f"📆 {fecha}",
                    font=FUENTES["etiqueta"],
                    fg=PALETA["blanco"],
                    bg=PALETA["principal"]
                )
                fecha_label.pack(side="left", padx=10, pady=6)
                
                total_label = tk.Label(
                    header_frame,
                    text=f"Total: {datos['total']} pacientes",
                    font=FUENTES["etiqueta"],
                    fg=PALETA["blanco"],
                    bg=PALETA["principal"]
                )
                total_label.pack(side="right", padx=10, pady=6)
                
                # Detalles de médicos
                detalles_frame = tk.Frame(fecha_frame, bg=PALETA["fondo"])
                detalles_frame.pack(fill="x", padx=10, pady=8)
                
                for detalle in datos['detalles']:
                    detalle_item = tk.Frame(detalles_frame, bg=PALETA["fondo"])
                    detalle_item.pack(fill="x", pady=3)
                    
                    tk.Label(
                        detalle_item,
                        text="→",
                        font=FUENTES["etiqueta"],
                        fg=PALETA["texto_secundario"],
                        bg=PALETA["fondo"]
                    ).pack(side="left", padx=(5, 8))
                    
                    tk.Label(
                        detalle_item,
                        text=f"{detalle['medico']}",
                        font=FUENTES["texto"],
                        fg=PALETA["texto"],
                        bg=PALETA["fondo"],
                        width=25,
                        anchor="w"
                    ).pack(side="left", padx=(0, 5))
                    
                    tk.Label(
                        detalle_item,
                        text=f"{detalle['especialidad']}",
                        font=FUENTES["texto"],
                        fg=PALETA["texto_secundario"],
                        bg=PALETA["fondo"]
                    ).pack(side="left", padx=(0, 10))
                    
                    tk.Label(
                        detalle_item,
                        text=f"{detalle['pacientes']} pacientes",
                        font=FUENTES["etiqueta"],
                        fg=PALETA["texto"],
                        bg=PALETA["fondo"]
                    ).pack(side="left")
        else:
            tk.Label(
                seccion_frame,
                text="Sin datos disponibles",
                font=FUENTES["texto"],
                fg=PALETA["texto_secundario"],
                bg=PALETA["superficie"]
            ).pack(anchor="w", pady=5, padx=10)
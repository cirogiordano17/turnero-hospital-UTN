"""
Barra de acciones de una tabla de sección (spec 002).

Reemplaza a la columna "Acciones": los botones van en una barra arriba de
la tabla y actúan sobre la fila elegida. La misma pieza sirve para las
cuatro tablas de sección, así la regla de habilitación, las teclas y la
selección son iguales en todas.
"""
from dataclasses import dataclass
from tkinter import ttk
from typing import Callable, Optional

import ttkbootstrap as tb


@dataclass
class Accion:
    """
    Un botón de la barra.

    - `texto`: lo que dice el botón.
    - `funcion`: recibe los valores de la fila elegida y hace la acción
      (abre el diálogo o la confirmación).
    - `estilo`: "primary" (principal), "danger" (destructivo) o None (sin rol).
    - `disponible`: recibe los valores de la fila y dice si la acción se
      puede hacer con ella. Sin función, siempre se puede.
    """
    texto: str
    funcion: Callable
    estilo: Optional[str] = None
    disponible: Optional[Callable] = None


class TablaConAcciones:
    """
    Arma la barra de acciones de una tabla ya creada por la vista.

    Cada fila de la tabla usa su identificador (número de turno, de paciente,
    matrícula o ID de especialidad) como clave, así después de recargar se
    puede saber si la fila elegida sigue en la tabla.
    """

    def __init__(self, tabla, barra, acciones, principal, baja):
        """
        `principal` y `baja` son las posiciones, en `acciones`, de la acción
        que ejecuta Enter y de la que ejecuta Supr.
        """
        self.tabla = tabla
        self.acciones = list(acciones)
        self.principal = principal
        self.baja = baja

        # Una sola fila elegida por vez (RF-8).
        tabla.configure(selectmode="browse")

        self.botones = [self._crear_boton(barra, i, accion) for i, accion in enumerate(self.acciones)]

        # Las flechas y el clic cambian la fila elegida: se actualizan los botones.
        tabla.bind("<<TreeviewSelect>>", lambda _evento: self.actualizar_botones(), add="+")
        # Enter y Supr, del teclado principal y del numérico. Van atadas a la
        # tabla, no a la ventana: con el foco en un campo de texto no actúan.
        for tecla in ("<Return>", "<KP_Enter>"):
            tabla.bind(tecla, lambda _evento: self._por_tecla(self.principal))
        for tecla in ("<Delete>", "<KP_Delete>"):
            tabla.bind(tecla, lambda _evento: self._por_tecla(self.baja))

        self.actualizar_botones()

    def _crear_boton(self, barra, indice, accion):
        """Un botón principal o destructivo con su estilo, o uno sin rol."""
        comando = lambda: self._ejecutar(indice)
        if accion.estilo:
            boton = tb.Button(barra, text=accion.texto, command=comando, bootstyle=accion.estilo)
        else:
            boton = ttk.Button(barra, text=accion.texto, command=comando)
        boton.pack(side="left", padx=(0, 8))
        return boton

    def fila_elegida(self):
        """Los valores de la fila elegida, o None si no hay ninguna."""
        elegidas = self.tabla.selection()
        if not elegidas:
            return None
        return tuple(self.tabla.item(elegidas[0], "values"))

    def actualizar_botones(self):
        """Habilita las acciones disponibles para la fila elegida; sin fila, ninguna."""
        fila = self.fila_elegida()
        for accion, boton in zip(self.acciones, self.botones):
            habilitado = fila is not None and (accion.disponible is None or accion.disponible(fila))
            boton.state(["!disabled"] if habilitado else ["disabled"])

    def recargar(self, filas):
        """
        Reemplaza las filas de la tabla. `filas` es una lista de
        (clave, valores, etiquetas).

        Si la fila elegida sigue en la tabla, queda elegida y a la vista
        (RF-16); si no, no queda ninguna elegida (RF-17). El foco de teclado
        no se mueve: si estaba en la tabla, sigue ahí.
        """
        elegidas = self.tabla.selection()
        elegida = elegidas[0] if elegidas else None

        self.tabla.delete(*self.tabla.get_children())
        for clave, valores, etiquetas in filas:
            self.tabla.insert("", "end", iid=str(clave), values=valores, tags=etiquetas)

        if elegida is not None and self.tabla.exists(elegida):
            self.tabla.selection_set(elegida)
            # Las flechas siguen desde esta fila.
            self.tabla.focus(elegida)
            self.tabla.see(elegida)
        else:
            self.tabla.selection_set(())
        self.actualizar_botones()

    def _ejecutar(self, indice):
        """Hace la acción con la fila elegida, si su botón está habilitado (RF-13)."""
        fila = self.fila_elegida()
        if fila is None or self.botones[indice].instate(["disabled"]):
            return
        # La acción espera a que se cierre su diálogo o su confirmación.
        self.acciones[indice].funcion(fila)
        # La acción puede haber cerrado la pantalla de la tabla.
        if self.tabla.winfo_exists():
            self.tabla.focus_set()  # RF-15

    def _por_tecla(self, indice):
        """Enter o Supr: hace la acción y corta la tecla, para que la tabla no la use."""
        self._ejecutar(indice)
        return "break"

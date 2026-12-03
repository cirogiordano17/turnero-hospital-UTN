# ADR-002 — ttkbootstrap para el aspecto de la interfaz

Estado: aceptado (2026-12-03)

## Contexto
El usuario pidió que la interfaz se vea "más moderna, como un sanatorio moderno". La spec 001 (base visual) pide una paleta propia que cumpla el contraste mínimo AA en todos sus pares de texto y fondo, y una tipografía única (Segoe UI).

Hoy el aspecto sale de dos bibliotecas:
- sv-ttk, que da el tema claro de toda la app (`frontend/styles/theme.py`);
- tkcalendar, que da el campo de fecha con calendario (`DateEntry`) del diálogo de rango de fechas de los reportes (`frontend/dialogs/filtro_fechas_dialog.py`).

Cuatro de las cinco secciones (Turnos, Pacientes, Médicos y Especialidades) giran alrededor de una tabla, y la app tiene 9 tablas en total. Todas son `ttk.Treeview`, la tabla que trae Tkinter. Cualquier biblioteca de temas tiene que poder darles estilo.

## Decisión
Se usa ttkbootstrap 2.2.7 con un tema propio, "clinica_serena", armado con los colores de la paleta de la spec 001.
- Pide `pillow>=10,<14`. Pillow ya está instalada porque la usan matplotlib y reportlab, y su versión (12.2.0) cumple.
- Reemplaza a sv-ttk (el tema) y a tkcalendar (trae su propio `DateEntry`). El saldo es una dependencia menos: entra una y salen dos.
- Se probó antes de decidir (tarea T1 de la spec 001), fuera del repo y con Python 3.13.7 y Tk 8.6.15: el tema con la paleta, la tabla con fila seleccionada y fila bajo el mouse, el `DateEntry` con formato aaaa-mm-dd, el botón principal y el campo de texto funcionaron.

## Alternativas descartadas
- CustomTkinter: no tiene tabla. Las pantallas principales seguirían con `ttk.Treeview` con estilo puesto a mano, mezclado con los widgets de CustomTkinter, y además obliga a reescribir casi todos los widgets de la app.
- Seguir con sv-ttk y sumar estilos propios con `ttk.Style`: la paleta queda atada al azul de sv-ttk. Era el plan B si la prueba de T1 fallaba; no hizo falta.

## Consecuencias
- sv-ttk sale del código al reescribir el tema (tarea T4) y tkcalendar al cambiar el diálogo de rango de fechas (tarea T9).
- La versión queda fijada en este ADR y en la tabla de stack de `manifest.md`, porque todavía no hay `requirements.txt` (deuda 7 de `docs/architecture.md`).
- Lo que encontró T1 y condiciona cómo se usa:
  - Los botones cambian de color con los estados `hover` (mouse encima) y `pressed` (apretado), no con `active`. Para que el botón destructivo no pase a un rojo fuera de la paleta con el mouse encima, hay que fijarle el color en esos estados.
  - La tabla no tiene un estado propio para la fila bajo el mouse: se pinta con una etiqueta de fila (`tag_configure`) y siguiendo el movimiento del mouse en cada tabla.
  - `get_date()` del `DateEntry` devuelve fecha con hora (`datetime`), no solo fecha (`date`) como tkcalendar. El diálogo de rango de fechas tiene que convertirla para que el resto del código siga recibiendo lo mismo.
  - Con una segunda ventana raíz (los tests crean más de una), ttkbootstrap arma un objeto de estilos nuevo. El tema se registra solo si todavía no figura en la lista de temas; así, en T1, la segunda ventana tuvo el tema, la fila seleccionada y `get_date()` correctos.
- Riesgo menor: ttkbootstrap usa el color de fila seleccionada (#D7ECEE) también en barras de progreso, escalas y algunos bordes. Hoy la app no usa barras de progreso ni escalas; si una spec posterior las suma, hay que revisar el contraste de ese uso.

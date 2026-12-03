# Tareas 001 — Base visual
Spec: `spec.md` (aprobada) · Plan: `plan.md`. Orden de dependencia; una tarea por sesión. Al cerrar cada una: tests en verde, tarea marcada y 2-3 líneas en `MEMORY.md`.

- [x] **T1. Prueba técnica de ttkbootstrap (puede frenar el plan).** RF-10, RF-13, RF-14, RF-15
  - Fuera del repo, en una carpeta temporal con un entorno virtual aparte y Python 3.13, instalar ttkbootstrap y anotar qué versiones resuelve pip para ttkbootstrap y Pillow.
  - Abrir una ventana mínima con estos elementos:
    - el tema "clinica_serena" registrado con los colores de la paleta;
    - una Treeview con fila seleccionada y fila bajo el mouse;
    - un `DateEntry` con formato `%Y-%m-%d`;
    - un botón principal;
    - un campo de texto.
  - Comprobar:
    - si `DateEntry` tiene `get_date()`;
    - si el color de foco y los estados `active`/`pressed` de los botones se pueden fijar con colores de la paleta (decisión 1 de "Dudas resueltas" del plan);
    - si se puede crear una segunda ventana raíz después de destruir la primera (para los tests).
  - Hecho cuando: en `MEMORY.md` figuran la versión exacta de ttkbootstrap y de Pillow, y el resultado de cada comprobación ("funciona" o "no funciona y por qué"). Si algo esencial falla (el tema, la Treeview o el DateEntry), la tarea PARA y se vuelve al usuario con la alternativa sv-ttk + `ttk.Style` propio, sin probar otra biblioteca.
  - Resultado (2026-12-03): todo funciona con ttkbootstrap 2.2.7 (pide `pillow>=10,<14`; en el entorno aparte resolvió Pillow 13.0.0, la 12.2.0 ya instalada también cumple), Python 3.13.7 y Tk 8.6.15.
  - Decisión: seguir con ttkbootstrap 2.2.7, registrando el tema con `ThemeDefinition("clinica_serena", colores, mode="light")` y `Style().register_theme(...)`, con los 16 colores tal cual. Descartada: la alternativa sv-ttk + `ttk.Style` propio, porque no hizo falta (el tema, la Treeview y el DateEntry funcionan).
  - Diferencias con lo que asume el plan (para T4 y T9):
    - Los botones usan los estados `hover` y `pressed` (no `active`). `style.map` reemplaza la lista entera, así que hay que repetir `disabled`. Se fijó `#0B3B4F` en `background`, `darkcolor`, `lightcolor` y `bordercolor`.
    - El destructivo, sin tocar, pasa a `#c9271a` al pasar el mouse (fuera de la paleta). Para que "quede igual" hay que mapearlo a `#B42318` como el principal.
    - El botón base (`TButton`) sale gris neutro. El principal necesita `bootstyle="primary"` (estilo `primary.TButton`).
    - En los botones rellenos, ttkbootstrap dibuja el foco en blanco sobre el relleno. Con `principal` el foco del botón principal no se vería. En campos y tablas, `principal` sí se ve.
    - La Treeview no tiene estado de fila bajo el mouse: hace falta una etiqueta (`tag_configure`) y un `bind("<Motion>")` en cada tabla, no solo el estilo.
    - `DateEntry` recibe `date_format` (`dateformat` está en desuso). `get_date()` devuelve `datetime`, no `date`: en T9 hay que pasar `.date()` al callback para que siga llegando un `date` (RF-20).
    - Con dos ventanas raíz seguidas, la segunda tiene un `Style` nuevo (no es el mismo objeto). Registrando el tema si no figura en `theme_names()`, funciona: tema, fila seleccionada y `get_date()` correctos.

- [ ] **T2. ADR-002 de ttkbootstrap.** RF-10, RF-14
  - Escribir `docs/decisions/002-ttkbootstrap.md` con contexto, decisión (versión exacta de T1), alternativas descartadas (CustomTkinter: no tiene tabla y obliga a reescribir casi todos los widgets; seguir con sv-ttk: paleta atada a su azul) y consecuencias (salen sv-ttk y tkcalendar; sin `requirements.txt` por ahora, deuda 7).
  - Sumar la fila en `docs/decisions/README.md`.
  - Hecho cuando: el ADR existe con las cuatro secciones y la versión exacta, figura en la tabla del README de decisiones, y cada afirmación del ADR se puede señalar en el resultado de T1 o en el código.

- [ ] **T3. Paleta en un solo lugar y test de contraste.** RF-10, RF-12, RF-13, RF-14
  - Primero `tests/test_paleta.py`, que falla.
  - Después `frontend/styles/paleta.py`, con `PALETA`, `PARES_TEXTO_FONDO`, `COLORES_HORARIO_PROVISORIOS`, `FUENTES` y `contraste()`.
  - Hecho cuando: pasan `test_pares_cumplen_minimo`, `test_contraste_valores_conocidos`, `test_pares_usan_colores_de_la_paleta` y `test_fuentes_lista_cerrada`, y `python -m pytest tests/ -q` está en verde.

- [ ] **T4. Tema "clinica_serena" con ttkbootstrap.** RF-10, RF-11, RF-13, RF-14
  - Reescribir `frontend/styles/theme.py` para aplicar el tema y las fuentes desde `paleta.py`, con `COLORES_TEMA` expuesto. Sale `sv_ttk`.
  - En `main_window.py`, la raíz pasa a ser la ventana de ttkbootstrap (todavía con pestañas).
  - Actualizar la línea de stack de `AGENTS.md` y `manifest.md` (sv-ttk → ttkbootstrap; tkcalendar sigue hasta T9).
  - Hecho cuando: `test_colores_del_tema_en_la_paleta` pasa, los tests están en verde y la app abre con `python -m frontend.app` con los colores y la tipografía nuevos, sin tracebacks en la terminal.

- [ ] **T5. Barra lateral, encabezado y atajos.** RF-1 a RF-7, RF-9, RNF-2
  - Primero los tests de `tests/test_ventana_principal.py` (los que necesitan pantalla se saltean sin ella).
  - Después `MarcoPrincipal` y `texto_fecha` en `main_window.py`, y `run_app` armado con las cinco vistas reales.
  - Hecho cuando: pasan `test_texto_fecha`, `test_orden_y_seccion_inicial`, `test_clic_marca_activa`, `test_atajos`, `test_atajo_no_escribe`, `test_no_reconstruye` y `test_encabezado_y_fecha` (en el equipo de desarrollo, con pantalla, ninguno salteado). Además, en la app real Alt+1 a Alt+5 cambian de sección y, al volver a Turnos, el filtro elegido sigue igual.

- [ ] **T6. Ventana maximizada, tamaño mínimo, tabla de Turnos y título de Reportes.** RF-8, RF-16, RF-17, RF-18, RF-19
  - `tamano_minimo` y `run_app` (maximizada y mínimo).
  - En `turnos_view.py`, la tabla pasa a colgar de su recuadro y se achica la altura que pide.
  - En `reportes_view.py`, se saca el título y se achican los márgenes.
  - Hecho cuando: pasa `test_tamano_minimo`, los tests están en verde y, a mano, se cumplen las cuatro comprobaciones siguientes:
    - la app abre maximizada con el título de siempre;
    - restaurada, no baja de 1100×640;
    - la tabla de Turnos está dentro de su recuadro;
    - a 1366×768 con escala 100 %, Turnos y Reportes se ven completas, sin barras de desplazamiento salvo en tablas.

- [ ] **T7. Test de fijados + pantallas, scroll y diálogos de ABM.** RF-10, RF-11, RF-14
  - Crear `tests/test_fijados.py` con la lista `PENDIENTES` (`xfail(strict=True)`) de todos los archivos que hoy fallan.
  - Limpiar y sacar de la lista: las cinco vistas, `widgets/scrollable_frame.py` y los seis diálogos de alta y modificación de paciente, médico y especialidad.
  - Hecho cuando: esos archivos pasan el test sin xfail y los tests están en verde. A mano: se abren Crear y Modificar paciente, médico y especialidad, y se ven con la paleta y Segoe UI.

- [ ] **T8. Diálogos de turnos.** RF-10, RF-11, RF-14
  - Limpiar `programar_turno_dialog.py` (libre/ocupado desde `COLORES_HORARIO_PROVISORIOS`), `atender_turno_dialog.py`, `agregar_receta_dialog.py` y `ver_historial_dialog.py`, y sacarlos de `PENDIENTES`.
  - Hecho cuando: los cuatro pasan el test sin xfail y los tests están en verde. A mano se programa un turno, se atiende con receta y se ve el historial: todo funciona como antes y los textos de las celdas libre/ocupado entran completos.

- [ ] **T9. Diálogos de reportes y salida de tkcalendar.** RF-10, RF-11, RF-14, RF-15
  - `filtro_fechas_dialog.py` con el `DateEntry` de ttkbootstrap (formato aaaa-mm-dd) y botones ttk; `ventana_reporte_dialog.py` y las dos ventanas de tabla con la paleta.
  - `PENDIENTES` queda vacía y se borra.
  - En `AGENTS.md` y `manifest.md` se saca tkcalendar.
  - Hecho cuando: ningún archivo importa `tkcalendar` ni `sv_ttk` (búsqueda en el repo), `test_fijados.py` pasa para todos los archivos de `frontend/` sin xfail y los tests están en verde. A mano se generan los cuatro reportes, el rango de fechas devuelve los mismos datos que antes y no hay tracebacks.

- [ ] **T10. Cierre: recorrido completo y documentación.** RF-13, RF-19, RF-20
  - Recorrido manual de RF-20 (programar, atender con receta, cancelar, marcar inasistencia, ABM, historial, cuatro reportes).
  - Revisión de RF-13 con Tab en cada sección y de RF-19 en las cinco secciones a 1366×768 con escala 100 %, con una captura por sección.
  - Documentación: `docs/glosario.md` (dos términos), `docs/architecture.md` (barra lateral y styles), `MEMORY.md` (corregir CustomTkinter → ttkbootstrap) y `docs/historial/AAAA-MM-DD-base-visual.md`.
  - Hecho cuando: el recorrido no muestra diferencias de comportamiento ni tracebacks, las cinco capturas muestran todo el contenido sin cortes, el glosario tiene "Contraste mínimo AA (WCAG 2.1)" y "Foco (de teclado)" con su archivo, los tests están en verde y la spec puede pasar a "implementada".

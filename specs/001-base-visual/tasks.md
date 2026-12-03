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

- [x] **T2. ADR-002 de ttkbootstrap.** RF-10, RF-14
  - Escribir `docs/decisions/002-ttkbootstrap.md` con contexto, decisión (versión exacta de T1), alternativas descartadas (CustomTkinter: no tiene tabla y obliga a reescribir casi todos los widgets; seguir con sv-ttk: paleta atada a su azul) y consecuencias (salen sv-ttk y tkcalendar; sin `requirements.txt` por ahora, deuda 7).
  - Sumar la fila en `docs/decisions/README.md`.
  - Hecho cuando: el ADR existe con las cuatro secciones y la versión exacta, figura en la tabla del README de decisiones, y cada afirmación del ADR se puede señalar en el resultado de T1 o en el código.
  - Resultado (2026-12-03): `docs/decisions/002-ttkbootstrap.md` escrito (aceptado) y sumado a la tabla del README de decisiones. Cada afirmación sale del resultado de T1, del plan o del código (`theme.py`, `filtro_fechas_dialog.py`, las 9 tablas del plan).
  - Decisión: ttkbootstrap 2.2.7 con tema propio "clinica_serena", que reemplaza a sv-ttk y tkcalendar. Descartadas: CustomTkinter (no tiene tabla y obliga a reescribir casi todos los widgets) y seguir con sv-ttk + `ttk.Style` propio (paleta atada a su azul; plan B de T1 que no hizo falta).

- [x] **T3. Paleta en un solo lugar y test de contraste.** RF-10, RF-12, RF-13, RF-14
  - Primero `tests/test_paleta.py`, que falla.
  - Después `frontend/styles/paleta.py`, con `PALETA`, `PARES_TEXTO_FONDO`, `PARES_FOCO` (los 5 pares de la spec), `COLORES_HORARIO_PROVISORIOS`, `FUENTES` y `contraste()`.
  - Hecho cuando: pasan `test_pares_cumplen_minimo`, `test_pares_foco_cumplen_minimo`, `test_contraste_valores_conocidos`, `test_pares_usan_colores_de_la_paleta` y `test_fuentes_lista_cerrada`, y `python -m pytest tests/ -q` está en verde.
  - Resultado (2026-12-03): `tests/test_paleta.py` (primero en rojo: `ModuleNotFoundError` de `frontend.styles.paleta`) y `frontend/styles/paleta.py`. Tests 153/153. Los 17 pares (12 de texto y 5 de foco) dan entre 4,62 y 14,76; el más justo es #66717E sobre #F5F7F8. `paleta.py` no importa Tkinter (comprobado).
  - Decisión: `PALETA` con una clave por uso de la tabla de la spec, más `blanco` (texto e indicador sobre rellenos) y `foco`; los pares se arman con `PALETA[...]`, así un cambio de color no deja pares desactualizados. Descartada: escribir los pares con los códigos sueltos, porque el test de "colores de la paleta" pasaría aunque la paleta cambiara.
  - Fuera del plan: `COLORES_HORARIO_PROVISORIOS` guarda relleno, borde y texto de libre (#90EE90, green, darkgreen) y ocupado (#CCCCCC, gray, gray), copiados de `programar_turno_dialog.py`; el diccionario de fuentes usa "Segoe UI Semibold" para la seminegrita (como el plan).
  - Diferencia menor con la spec (no cambia requisitos): la tabla de pares de texto parece truncar y no redondear (#1F2933/#FFFFFF da 14,76, la spec dice ≈ 14,7; #52606D/#FFFFFF da 6,46, dice ≈ 6,4). Todos cumplen 4,5:1. El test compara con los valores de la spec que coinciden al redondear.

- [x] **T4. Tema "clinica_serena" con ttkbootstrap.** RF-10, RF-11, RF-13, RF-14
  - Reescribir `frontend/styles/theme.py`. Sale `sv_ttk`.
    - El tema se registra con `ThemeDefinition("clinica_serena", COLORES_TEMA, mode="light")` y `Style().register_theme(...)`, solo si no figura en `theme_names()`.
    - Fuentes desde `paleta.py`.
    - Foco blanco en los botones rellenos y `principal` en campos y tablas (RF-13).
    - Mapas `hover`/`pressed` de `primary.TButton` (#0B3B4F) y `danger.TButton` (#B42318), sobre `background`, `darkcolor`, `lightcolor` y `bordercolor`, repitiendo `disabled`.
    - Función `activar_fila_bajo_mouse(tabla)`.
  - En `main_window.py`, la raíz pasa a ser la ventana de ttkbootstrap (todavía con pestañas). Los botones principales existentes se marcan con `bootstyle="primary"` recién en T7 a T9, junto con la limpieza de cada archivo.
  - Actualizar la línea de stack de `AGENTS.md` y `manifest.md` (sv-ttk → ttkbootstrap 2.2.7; tkcalendar sigue hasta T9).
  - Hecho cuando:
    - pasan `test_colores_del_tema_en_la_paleta`, `test_aplicar_tema_dos_veces` y `test_fila_bajo_mouse` (estos dos con pantalla, en `tests/test_ventana_principal.py`, que se crea en esta tarea con el fixture de una sola ventana raíz), y los tests están en verde;
    - la app abre con `python -m frontend.app` con los colores y la tipografía nuevos, sin tracebacks;
    - a mano, en una ventana de prueba o en la app, un botón `primary` se pone #0B3B4F con el mouse encima y un `danger` sigue #B42318.
  - Resultado (2026-12-03): ttkbootstrap 2.2.7 instalado en el Python del equipo (Pillow sigue 12.2.0). `theme.py` reescrito (sale `sv_ttk`), `main_window.py` usa la ventana de ttkbootstrap, `test_colores_del_tema_en_la_paleta` en `tests/test_paleta.py` y `tests/test_ventana_principal.py` nuevo (primero en rojo: `ImportError`). Tests 156/156, ninguno salteado. Colores comprobados con una ventana de prueba fuera del repo que usa `aplicar_tema`: con el puntero movido de verdad encima, el píxel del `primary` da #0B3B4F y el del `danger` #B42318 (también presionado); la fila seleccionada gana sobre la etiqueta de fila bajo el mouse. La app abre contra `hospital_db` con fondo #F5F7F8, tabla blanca, fila seleccionada #D7ECEE y Segoe UI, sin tracebacks.
  - Decisión: los mapas de `hover`/`pressed` se arman leyendo el mapa que ya tiene el estilo y conservando sus entradas de `disabled`; antes se hace `configure` del estilo para que ttkbootstrap lo cree en ese momento y no lo vuelva a crear (pisando los colores) con el primer botón. Descartada: escribir a mano el color de `disabled`, porque es un tono que calcula ttkbootstrap (#F2F4F5) y no está en la paleta.
  - Fuera del plan:
    - `tb.Window(..., high_dpi=False)`: con la escala de pantalla del equipo (150 %), `high_dpi=True` (el valor por defecto) agranda los textos pero no los anchos fijos en píxeles y cortaba las columnas de Turnos. Con `False` la ventana se ve con las mismas proporciones que antes. A 100 % no hay diferencia.
    - `activar_fila_bajo_mouse` no guarda la fila anterior: la busca por la etiqueta (`tag_has`), así una recarga de la tabla no deja ids viejos.
    - Se mantienen `TButton padding=6` y `TLabel padding=4` del tema anterior, para no mover las pantallas antes de T6 a T9.
    - El botón deshabilitado sale con fondo #F2F4F5 y texto muy claro (valores de ttkbootstrap, fuera de la paleta). Revisarlo en T7 o en la spec 002.

- [x] **T5. Barra lateral, encabezado y atajos.** RF-1 a RF-7, RF-9, RNF-2
  - Primero los tests de `tests/test_ventana_principal.py` (los que necesitan pantalla se saltean sin ella).
  - Después `MarcoPrincipal` y `texto_fecha` en `main_window.py`, y `run_app` armado con las cinco vistas reales. Los botones de la barra lateral usan `Lateral.TButton`/`LateralActiva.TButton`, con el indicador de foco blanco.
  - Se reusa el fixture de T4: una sola ventana raíz por módulo, con `aplicar_tema` (que no vuelve a registrar el tema si ya existe).
  - Hecho cuando: pasan `test_texto_fecha`, `test_orden_y_seccion_inicial`, `test_clic_marca_activa`, `test_atajos`, `test_atajo_no_escribe`, `test_no_reconstruye` y `test_encabezado_y_fecha` (en el equipo de desarrollo, con pantalla, ninguno salteado). Además, en la app real Alt+1 a Alt+5 cambian de sección y, al volver a Turnos, el filtro elegido sigue igual.
  - Resultado (2026-12-03): 7 tests nuevos en `tests/test_ventana_principal.py` (primero en rojo: `ImportError` de `MarcoPrincipal`); `MarcoPrincipal`, `texto_fecha` y `SECCIONES` en `main_window.py`, y `run_app` sin pestañas. En `theme.py` se suman `Lateral.TFrame`, `EncabezadoTitulo.TLabel`, `EncabezadoFecha.TLabel` y el margen de los botones laterales. Las vistas no se tocaron. Tests 163/163, ninguno salteado. En la app real (contra `hospital_db`, con teclas y clics reales mandados a la ventana al frente): Alt+1 a Alt+5 cambian de sección y el encabezado; el filtro Todos/Todos de Turnos sigue igual al volver; con "gom" escrito en la búsqueda de Pacientes y el foco en el campo, Alt+3, Alt+4 y Alt+2 no escriben nada; con el foco en la tabla, Alt+5 también funciona. Foco blanco punteado visible en un botón lateral activo e inactivo. Sin tracebacks.
  - Decisión: las cinco vistas se construyen al abrir en la misma celda de una grilla y la activa se trae adelante con `tkraise`; los atajos se atan a la ventana principal (`bind` con `add="+"`) y `MarcoPrincipal.destroy` los saca. Descartadas: construir cada vista la primera vez que se visita (cambia cuándo aparece un error de base, RF-20) y `bind_all` (cambiaría de sección con el foco en un diálogo).
  - Fuera del plan:
    - `mostrar` siempre vuelve a tomar la fecha, también si se pide la sección activa (caso límite de medianoche); el resto no se toca.
    - Los tests simulan el atajo con `keysym` y `keycode`, porque sin el código de tecla el evento no lleva carácter y el test de RF-4 pasaría aunque se escribiera. `test_atajo_no_escribe` muestra la ventana mientras dura: oculta, Tk no le da el foco a nadie y el campo no recibe teclas. El test comprueba primero que la tecla sin Alt sí escribe.
    - El campo de texto de ttk ya ignora Alt+tecla; el "break" del atajo queda como respaldo.
    - Sigue para T6: la ventana abre en 1100×650 (con la escala 150 % del equipo se pasa por debajo de la barra de tareas), la tabla de Turnos fuera de su recuadro y el título "Reportes" repetido dentro de la sección.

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
  - En esos archivos, los botones principales pasan a `bootstyle="primary"`, y las tablas de Turnos, Pacientes, Médicos y Especialidades llaman a `activar_fila_bajo_mouse`.
  - Hecho cuando: esos archivos pasan el test sin xfail y los tests están en verde. A mano:
    - se abren Crear y Modificar paciente, médico y especialidad, y se ven con la paleta y Segoe UI;
    - en las cuatro tablas, la fila bajo el mouse se pinta #EEF3F5 y la seleccionada conserva #D7ECEE.

- [ ] **T8. Diálogos de turnos.** RF-10, RF-11, RF-14
  - Limpiar `programar_turno_dialog.py` (libre/ocupado desde `COLORES_HORARIO_PROVISORIOS`), `atender_turno_dialog.py`, `agregar_receta_dialog.py` y `ver_historial_dialog.py`, y sacarlos de `PENDIENTES`.
  - Botones principales con `bootstyle="primary"`. Las tablas de receta, atención e historial llaman a `activar_fila_bajo_mouse`.
  - Hecho cuando: los cuatro pasan el test sin xfail y los tests están en verde. A mano:
    - se programa un turno, se atiende con receta y se ve el historial, y todo funciona como antes;
    - los textos de las celdas libre/ocupado entran completos;
    - las tres tablas pintan la fila bajo el mouse.

- [ ] **T9. Diálogos de reportes y salida de tkcalendar.** RF-10, RF-11, RF-14, RF-15
  - `filtro_fechas_dialog.py` con el `DateEntry` de ttkbootstrap, `date_format="%Y-%m-%d"` (no `dateformat`, en desuso). `get_date()` devuelve `datetime`: `_aceptar` compara y le pasa al callback `.date()`, para que siga llegando un `date` (RF-20).
  - Botones ttk: Generar con `bootstyle="primary"`; Cancelar, que solo cierra, sin `danger`.
  - `ventana_reporte_dialog.py` y las dos ventanas de tabla con la paleta. Las dos tablas llaman a `activar_fila_bajo_mouse`.
  - `PENDIENTES` queda vacía y se borra.
  - En `AGENTS.md` y `manifest.md` se saca tkcalendar.
  - Hecho cuando: ningún archivo importa `tkcalendar` ni `sv_ttk` (búsqueda en el repo), `test_fijados.py` pasa para todos los archivos de `frontend/` sin xfail y los tests están en verde. A mano se generan los cuatro reportes, el rango de fechas devuelve los mismos datos que antes y no hay tracebacks.

- [ ] **T10. Cierre: recorrido completo y documentación.** RF-13, RF-19, RF-20
  - Recorrido manual de RF-20 (programar, atender con receta, cancelar, marcar inasistencia, ABM, historial, cuatro reportes).
  - Revisión de RF-13 con Tab en cada sección y de RF-19 en las cinco secciones a 1366×768 con escala 100 %, con una captura por sección.
  - Documentación: `docs/glosario.md` (dos términos), `docs/architecture.md` (barra lateral y styles), `MEMORY.md` (corregir CustomTkinter → ttkbootstrap) y `docs/historial/AAAA-MM-DD-base-visual.md`.
  - Hecho cuando: el recorrido no muestra diferencias de comportamiento ni tracebacks, las cinco capturas muestran todo el contenido sin cortes, el glosario tiene "Contraste mínimo AA (WCAG 2.1)" y "Foco (de teclado)" con su archivo, los tests están en verde y la spec puede pasar a "implementada".

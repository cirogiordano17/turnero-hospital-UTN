# Tareas 002 — Tablas y acciones
Spec: `spec.md` (aprobada) · Plan: `plan.md` (aprobado el 2026-12-04). Orden de dependencia; una tarea por sesión, implementada con los tests primero. Al cerrar cada una: `python -m pytest tests/ -q` en verde, tarea marcada y 2-3 líneas en `MEMORY.md`.

Desde T3, la app con el código nuevo se prueba contra la base descartable `turnero-mysql` (`DB_PORT=3307`) con la migración aplicada. `hospital_db` recibió la migración el 2026-12-04, después de T4, a pedido del usuario (6 especialidades antes y después, todas activas). La pantalla de referencia de RF-23 es la del equipo: no se cambia su resolución ni su escala para verificar. Los pasos a mano usan clics y teclas reales; el equipo de desarrollo está a escala 150 % (la app ve 1280×720 por `high_dpi=False`).

- [x] **T1. Regla de "turno con acciones" y hora del cambio en `Turno`.** RF-6, RF-9
  - Primero `test_entities.py::test_turno_con_acciones` y `test_entities.py::test_cancelar_con_ahora`, que fallan.
  - Después, en `entities/turno.py`: función `turno_con_acciones(estado, fecha, hoy)` (plan, diseño 2) y el parámetro `ahora` en `cancelar`, `marcar_inasistencia` y `_registrar_cambio`, que llega a `CambioEstado`.
  - Hecho cuando: pasan los dos tests nuevos (Programado de hoy y futuro → sí; Programado pasado, Atendido, Cancelado, Inasistencia → no; fecha `None` y Programado → sí; `cambios[-1]` guarda el `ahora` dado y sin `ahora` funciona como hoy), los tests existentes de `Turno` siguen pasando y no cambió nada fuera de `entities/`.
  - Hecha el 2026-12-04. Los dos tests quedaron dentro de `TestTurno` (`TestTurno::test_turno_con_acciones` y `TestTurno::test_cancelar_con_ahora`), como el resto del archivo; fallaron antes del código (ImportError y TypeError). Tests 221/221. Solo cambiaron `entities/turno.py` y `tests/test_entities.py`.
  - Decisión: `turno_con_acciones` es una función suelta del módulo que recibe el estado como texto, no un método de `Turno`. Descartado: método de instancia, porque la pantalla tiene solo los valores de la fila (texto del estado y fecha, que puede faltar) y armar un `Turno` pide horas y datos que la tabla no muestra. `ahora` se pasa tal cual a `CambioEstado`, que ya tomaba la hora actual cuando no se le da (`cambio_estado.py:19`), así que no hizo falta tocarlo. `programar` y `atender` no reciben `ahora` (el plan no lo pide).

- [x] **T2. Cancelar turno y No asistió por las reglas del turno, con registro en `cambio_estado`.** RF-9
  - Primero se actualizan los tests de cancelar e inasistencia de `test_gestor_turno.py` (los casos de la tabla de tests del plan), que fallan.
  - Después:
    - `Database.ejecutar_en_transaccion(pasos)` (`False` si un paso no cambia filas, `None` si hay error de MySQL; en los dos casos deshace todo);
    - `TurnoDAO.cambiar_estado_con_registro`, que reemplaza a `cambiar_estado`;
    - `GestorTurno.cancelar_turno(id, ahora)`, `registrar_inasistencia(id, ahora)`, `_cambiar_estado` y `_a_hora` (diseño 2);
    - `TurnoController.cancelar_turno` y `registrar_inasistencia` con `datetime.now()`; sale `cambiar_estado_turno`.
  - `turnos_view.py` solo cambia las dos llamadas a `cambiar_estado_turno` (hoy en `:217` y `:236`) por los métodos nuevos, con los mismos textos. Ver aviso y recarga de RF-9 en T8.
  - Hecho cuando:
    - pasan los tests de `test_gestor_turno.py`: Programado → `cambiar_estado_con_registro(1, "Programado", "Cancelado", ahora)` (y con "Inasistencia"); Atendido o Libre → `EstadoInvalidoError` sin llamar al DAO; DAO `False` → `EstadoInvalidoError`; `None` → `RuntimeError`; hora como `timedelta` → no falla;
    - ningún `.py` usa `cambiar_estado(` ni `cambiar_estado_turno` (búsqueda en el repo);
    - a mano, contra `turnero-mysql` (sin migración todavía, no hace falta): se cancela un turno Programado y se marca otro como inasistencia desde la tabla de Turnos; en la base cada turno cambió de estado y hay una fila nueva en `cambio_estado` con el estado anterior y el nuevo.
  - Hecha el 2026-12-04. Los tests de cancelar e inasistencia de `test_gestor_turno.py` fallaron antes del código (TypeError por `ahora`); quedan 12 en esas dos clases, con `Libre` también para inasistencia. Tests 227/227. La búsqueda de `cambiar_estado(` solo encuentra `GestorTurno._cambiar_estado(`, el método privado que pide el plan; `cambiar_estado_turno` no aparece. A mano, con la app real contra `turnero-mysql` y clics reales en la columna Acciones (filtro Próximos/Programados): turno 881 → Cancelado y 1527 → Inasistencia, con los textos de siempre; en la base, `cambio_estado` tiene las filas 11 y 12 con "Programado" → "Cancelado"/"Inasistencia" y la hora del clic. Además, `cambiar_estado_con_registro` sobre 881 (ya Cancelado) devolvió `False` y no agregó filas a `cambio_estado` (se deshizo el INSERT).
  - Decisión: `ejecutar_en_transaccion` recibe una lista de (consulta, parámetros) y revisa `rowcount` de cada paso en el mismo cursor, con un solo `commit` al final. Descartado: un `UPDATE` y después un `INSERT` con dos `ejecutar_consulta`, porque cada uno confirma por separado y un fallo del segundo dejaría un cambio de estado sin registro (plan, decisión 4). Fuera del plan: el controlador devuelve "Inasistencia registrada" como texto de éxito (la pantalla no lo muestra, usa el suyo); el gestor ya no devuelve `True` (los errores son excepciones); en el docstring de `cambiar_estado_con_registro` no se escribe "UPDATE" seguido de una palabra, porque `test_esquema.py` la toma como nombre de tabla.

- [x] **T3. Columna `activo` en especialidades, migración y reglas de `GestorEspecialidad`.** RF-24, RF-25, RF-28, RF-29, RF-30
  - Primero `tests/test_gestor_especialidad.py` (casos de la tabla de tests del plan), que falla.
  - Después:
    - `data/sql/create.sql` (columna e índice `activo`) y `data/sql/migrations/001_especialidad_activo.sql` (texto del plan);
    - `EspecialidadDAO`: `listar_activas` (reemplaza a `listar_todas`), `buscar_por_id` con `activo`, `buscar_por_nombre`, `insertar(id, nombre, descripcion)`, `contar_medicos_activos`, `dar_de_baja`; sale `eliminar`;
    - `GestorEspecialidad`: `crear_especialidad(id, …)`, `modificar_especialidad`, `dar_de_baja`, `listar_activas` (diseño 5); sale `eliminar_especialidad`.
  - Correr la migración en `turnero-mysql`.
  - Hecho cuando:
    - pasa `test_gestor_especialidad.py`: alta con ID activo, ID dado de baja, nombre dado de baja y alta correcta; modificación con nombre de otra dada de baja, con su propio nombre y sobre una inexistente o dada de baja; baja con 2 médicos activos → `ValidacionError` con el texto exacto de la spec, con 0 → `dar_de_baja(id)`; `EspecialidadDAO` sin `eliminar`;
    - `test_esquema.py` sigue pasando;
    - en `turnero-mysql`: antes y después de la migración, la cantidad de especialidades es la misma y todas quedan con `activo = 1` (RF-29); correrla no borró ningún dato.
  - Hecha el 2026-12-04. `tests/test_gestor_especialidad.py` (17 tests) falló entero antes del código (el DAO falso no tenía `buscar_por_nombre`, `listar_activas`, etc.). Tests 244/244, `test_esquema.py` incluido. Migración corrida solo en `turnero-mysql` (3307): antes 7 especialidades sin columna `activo`; después 7, las 7 con `activo = 1`, índice `idx_activo` creado, y `medico_especialidad` (11) y turnos con especialidad (23) iguales. Contra esa base, las consultas nuevas del DAO responden bien (lectura; `dar_de_baja(99999)` → `False`) y `buscar_por_nombre("cardiologia")` encuentra "Cardiología". La app contra `hospital_db` sin migrar no cambia todavía: ninguna pantalla usa `GestorEspecialidad`, y de `EspecialidadDAO` las pantallas solo llegan a `GestorMedico`, que no llama a `buscar_por_id` en lo que usan (solo `asignar_especialidad`, que nadie llama).
  - Decisión: el gestor comparte dos ayudas privadas, `_buscar_activa` (modificar y baja) y `_rechazar_nombre_dado_de_baja` (alta y modificación), y en el alta el nombre se compara también contra el propio ID, igual que en la modificación. Descartado: repetir las comprobaciones en cada método como el seudocódigo del plan; el resultado es el mismo (en el alta, si llega a mirar el nombre, el ID no existe, así que no puede coincidir) y el texto de cada aviso queda en un solo lugar. Fuera del plan: `insertar` devuelve `bool` (ya no un ID nuevo, porque el ID viene cargado) y `contar_medicos_activos` devuelve 0 si la consulta no trae fila; se quitó `listar_especialidades` del gestor (nadie la usaba) en lugar de dejarla junto a `listar_activas`.

- [x] **T4. Pantalla de Especialidades sin SQL y baja lógica.** RF-24, RF-25, RF-28, RF-30, RNF-3
  - `EspecialidadesController` delega en `GestorEspecialidad` (como `medicos_controller.py`), con las validaciones y la traducción de errores del plan; deja de importar `data/database.py`; `eliminar` pasa a `dar_de_baja`.
  - En `especialidades_view.py`, la parte "Eliminar" de la columna Acciones (que se va en T9) llama a `_dar_de_baja_especialidad`, con la confirmación y los textos de la tabla "Textos" de la spec.
  - Primero, `tests/test_sin_borrado_especialidad.py` con la parte de RF-30 (ningún `DELETE FROM Especialidad` en los `.py`) y la de la estructura (`activo` en `create.sql`, migración con `SET NAMES utf8mb4;` que agrega `activo`).
  - Hecho cuando:
    - pasa `test_sin_borrado_especialidad.py` (esas partes) y los tests están en verde;
    - a mano, contra `turnero-mysql`: dar de baja una especialidad sin médicos activos muestra "✓ Especialidad '<nombre>' dada de baja correctamente", desaparece de la tabla y en la base sigue con `activo = 0`; con un médico activo se rechaza con "No se puede dar de baja. Hay 1 médico(s) activo(s) asignado(s)"; con solo médicos dados de baja se acepta; crear con el ID o el nombre de la dada de baja muestra el aviso de la spec; alta y modificación normales funcionan como antes.
  - Hecha el 2026-12-04. `tests/test_sin_borrado_especialidad.py` (3 tests) falló en la parte de RF-30 antes del código (encontró el borrado en `especialidades_controller.py`); las dos de estructura ya pasaban por T3. Tests 247/247. A mano, contra `turnero-mysql` y la pantalla real (botón Crear y sus diálogos, clics del mouse en la columna Acciones; el sí/no respondido por el script de prueba): alta de 992 y 993 y modificación de 993 con los textos de siempre; baja de 992 (sin médicos) → "✓ Especialidad 'Prueba T4 Sin Medicos' dada de baja correctamente", sale de la tabla y en la base sigue con `activo = 0`; Neurología (1 médico activo) → "No se puede dar de baja. Hay 1 médico(s) activo(s) asignado(s)" y sigue activa; 993 con solo el médico dado de baja 12347 → aceptada; alta con ID 992 y con el nombre de 992 (también en minúsculas) y modificación de 991 con el nombre de 993 → avisos de la spec; ID activo (1) → "Ya existe una especialidad con ID 1"; nombre activo (Cardiología) → "No se pudo crear la especialidad", como antes. Datos creados en `turnero-mysql`: especialidades 992 "Prueba T4 Sin Medicos" y 993 "Prueba T4 Solo Bajas" (las dos dadas de baja) y `medico_especialidad` (12347, 993).
  - **Contra `hospital_db` sin migrar, la pantalla de Especialidades ya no funciona desde T4** (antes de lo que decía el plan, T5). Comprobado solo leyendo (`EspecialidadesController().listar()` con el puerto por defecto): devuelve `[]` y queda en el registro el error 1054 "Unknown column 'activo'", aunque la base tiene 6 especialidades. La tabla se ve vacía; por el código, crear daría "No se pudo crear la especialidad" y modificar o dar de baja, "No se encontró especialidad con ID …" (no se probó para no escribir en esa base). Se arregla al correr la migración 001 (T10) o usando `turnero-mysql`.
  - Decisión: el controlador pasa los errores a texto en un solo lugar (`_hacer`, que recibe la acción del gestor y el texto de éxito) y `listar()` sigue devolviendo `[]` si la base falla, como antes. Descartado: copiar el `try/except` en cada método como `medicos_controller.py`; con cuatro tipos de error serían tres copias iguales. Fuera del plan: el texto de la columna Acciones pasa de "🗑️ Eliminar" a "🗑️ Dar de baja", porque la acción ya no borra y la columna sigue hasta T9; la función de la pantalla recibe `(id, nombre)` y no la fila, porque todavía la llama el clic en la columna (T9 la adapta a la barra).

- [x] **T5. Listas de especialidades solo con las activas.** RF-26, RF-27, RNF-3
  - Primero: `test_gestor_medico.py::test_listar_especialidades_activas`, `test_ventana_principal.py::test_al_mostrar` y la parte de RNF-3 de `test_sin_borrado_especialidad.py` (ningún archivo de `frontend/` con `FROM`, `INTO` o `UPDATE` seguidos de `Especialidad`), que fallan.
  - Después:
    - `GestorMedico.listar_especialidades_activas` y `MedicosController.listar_especialidades_activas` (claves `id`, `nombre`, `descripcion`);
    - `TurnoDAO.listar_especialidades` con `descripcion` y `WHERE activo = 1`;
    - `crear_medico_dialog.py` y `programar_turno_dialog.py` piden la lista a su controlador (sin SQL; el resto de las consultas de Programar no se toca);
    - `medicos_view._cargar_especialidades` por el controlador, con la vuelta a "Todas", y `al_mostrar()`;
    - `MarcoPrincipal.mostrar` llama a `al_mostrar()` si la vista lo tiene.
  - Hecho cuando:
    - pasan los tres tests nuevos y los tests están en verde;
    - a mano, contra `turnero-mysql`: con el filtro de Médicos puesto en una especialidad, se la da de baja en Especialidades, se vuelve con Alt+3 y el filtro está en "Todas" sin esa opción; no aparece en Crear médico ni en Programar turno; un turno que ya tenía esa especialidad sigue mostrando su nombre en Turnos y conserva sus acciones (RF-27).
  - Hecha el 2026-12-04. Los tres tests fallaron antes del código (`GestorMedico` sin el método, `al_mostrar` no llamado, y las consultas de `crear_medico_dialog.py`, `programar_turno_dialog.py` y `medicos_view.py`). `test_listar_especialidades_activas` quedó en la clase nueva `TestGestorMedicoEspecialidades`. Tests 250/250. A mano, contra `turnero-mysql`, con la app real y clics y teclas reales (la pantalla del equipo se vio de 1366×768 en las capturas): filtro de Médicos en "Prueba T5 Filtro" (0 de 7) → Alt+4 → "Dar de baja" y "Sí" → "✓ Especialidad 'Prueba T5 Filtro' dada de baja correctamente" → Alt+3: filtro en "Todas", 7 médicos y la lista sin esa opción (tampoco 992 ni 993); Crear médico y Programar turno muestran las 7 activas (con descripción), y Programar sigue al paso 2 con Cardiología (4 médicos); en Turnos, el 1455 sigue con "Prueba T5 Filtro" y "Cancelar" funcionó (en la base: Cancelado y fila 13 de `cambio_estado`). Un filtro en una especialidad activa (Cardiología) se conserva al ir y volver con Alt+1 y Alt+3; Refrescar lo vuelve a "Todas", como antes. Sin errores en la salida de la app. Contra `hospital_db`, solo lectura: las dos listas nuevas traen las 6 especialidades. Datos creados en `turnero-mysql`: especialidad 994 "Prueba T5 Filtro" (sin médicos, ahora dada de baja) y el turno 1455 (antes Libre, de hoy, de 12348) pasado a Programado con paciente 1 y especialidad 994, después Cancelado desde la app.
  - Decisión: la lista del filtro de Médicos se carga dentro de `_refresh`, que ya se llama al construir la vista, con Refrescar y después de crear, modificar o dar de baja un médico; `al_mostrar` solo recarga esa lista. Descartado: llamar a `_cargar_especialidades` aparte en el constructor y en Refrescar, porque al construir la cargaría dos veces y había que acordarse de sumarla en cada lugar que recarga. Fuera del plan: `MedicosController.listar_especialidades_activas` devuelve `[]` si la base falla (lo registra en el log), como hacían las tres consultas viejas; en el test de `al_mostrar` la vuelta a Médicos se hace con el botón de la barra lateral y no con Alt+3, porque con la ventana de prueba oculta la tecla dejaba de llegar después de los otros tests del archivo (los atajos ya los cubre `test_atajos` y pasan por el mismo `mostrar`).

- [x] **T6. Colores por estado en la paleta y estilo de tabla de Turnos.** RF-3, RF-18, RF-19, RF-20
  - Primero: `test_paleta.py::test_pares_estado_turno` (nuevo), `test_paleta.py::test_paleta_valores_de_la_spec` (actualizado), `test_ventana_principal.py::test_boton_deshabilitado_con_paleta` ampliado a `danger.TButton` y un test con pantalla de `Estados.Treeview` (sin `selected` en el color de texto, con el borde de foco y la altura de fila del estilo base), que fallan.
  - Después:
    - `paleta.py`: cuatro colores de estado, `COLORES_ESTADO_TURNO`, `PARES_ESTADO_TURNO`; el comentario de `COLORES_HORARIO_PROVISORIOS` pasa a "spec 005";
    - `theme.py`: `Estados.Treeview`, `activar_colores_por_estado(tabla)` y `etiqueta_estado(estado)` (diseño 3). Si el estilo derivado no hereda el foco o la altura, se copian (riesgo del plan).
  - Hecho cuando: los 12 pares dan ≥ 4,5:1 y son los de la spec, `test_fijados.py` sigue pasando, `PARES_TEXTO_FONDO` sigue con 12 pares, los tests están en verde y `etiqueta_estado("Otro")` devuelve `None`. Todavía ninguna pantalla usa el estilo nuevo (lo usa T8).
  - Hecha el 2026-12-04. Antes del código, `test_paleta.py` y `test_ventana_principal.py` fallaron al importar (`COLORES_ESTADO_TURNO`, `PARES_ESTADO_TURNO`, `activar_colores_por_estado` y `etiqueta_estado` no existían). La parte de `danger.TButton` deshabilitado no necesitó código: `_aplicar_estados_de_botones` ya lo mapeaba desde la spec 001; el test ahora crea los tres botones deshabilitados y lo comprueba. Tests nuevos: `test_pares_estado_turno`, `test_etiqueta_estado` y `test_estilo_estados_treeview`. Tests 253/253, ninguno salteado. `test_fijados.py` sigue pasando y `PARES_TEXTO_FONDO` sigue con 12 pares.
  - Riesgo del plan comprobado: `Estados.Treeview` hereda de `Treeview` la altura de fila (28), el fondo de la fila elegida (#D7ECEE) y el borde de foco (#0F6E78), así que no se copió nada. Verificado además en una ventana de prueba fuera del repo, en la pantalla del equipo como está hoy (1366×768 al 100 %, 96 ppp), leyendo el color de un píxel del texto y del fondo: cada estado conserva su color de texto en la fila normal (#FFFFFF), la elegida (#D7ECEE) y la que tiene la etiqueta de fila bajo el mouse (#EEF3F5); un estado desconocido queda en #1F2933; el botón `danger` deshabilitado se ve con fondo #F5F7F8.
  - **Para T8:** `ttkbootstrap.Treeview(style="Estados.Treeview")` descarta el nombre y deja `Treeview` (comprobado: así la fila elegida pierde el color del estado y sale #1F2933). Con `ttk.Treeview` (la que usa `turnos_view.py`) o con `configure(style=...)` después de crearla, el estilo queda. `activar_colores_por_estado` usa `configure`, así que funciona con las dos; no pasar el estilo al crear la tabla.
  - Decisión: el color va por etiquetas en un estilo propio `Estados.Treeview` que solo cambia el mapa del color de texto (sin entrada para `selected`), como el diseño 3. Descartado: sacar la entrada `selected` del estilo `Treeview` base, que también funcionaría pero cambia las otras 8 tablas. Fuera del plan: `etiqueta_estado(None)` también devuelve `None` (no está en `COLORES_ESTADO_TURNO`), y `PARES_ESTADO_TURNO` se arma recorriendo `COLORES_ESTADO_TURNO`, así un color nuevo suma sus tres pares solo.

- [ ] **T7. `TablaConAcciones`: barra, habilitación, teclado, selección y foco.** RF-3, RF-5, RF-7, RF-8, RF-10, RF-11, RF-12, RF-13, RF-14, RF-15, RF-16, RF-17
  - Primero `tests/test_tabla_acciones.py` (casos de la tabla de tests del plan, con una tabla y acciones falsas, una sola ventana raíz y `focus_force()` para las teclas), que falla.
  - Después `frontend/widgets/tabla_acciones.py` (diseño 1). Ninguna vista lo usa todavía.
  - Hecho cuando pasa `test_tabla_acciones.py`, ninguno salteado en el equipo de desarrollo, y los tests están en verde. Comprueba:
    - sin fila elegida, todo deshabilitado; al elegir una, se habilitan las disponibles; con `disponible` en falso, solo esa queda deshabilitada;
    - estilos `primary.TButton`, `danger.TButton` y `TButton`;
    - `selectmode == "browse"` y una sola fila elegida;
    - `<Down>` cambia la fila y los botones;
    - Enter y Enter numérico → principal; Supr y Supr numérico → baja; con el botón deshabilitado no pasa nada;
    - el foco vuelve a la tabla después de la acción;
    - recargar con la fila en otra posición la deja elegida y a la vista; sin la fila, nada elegido, botones deshabilitados y foco en la tabla.

- [ ] **T8. Turnos: barra de acciones, colores por estado y filtros en una fila.** RF-1, RF-2, RF-4, RF-6, RF-9, RF-11, RF-12, RF-18, RF-21, RF-23
  - Primero, la parte de Turnos de `tests/test_vistas_secciones.py` (vista real con controlador falso y `hoy` fijo), que falla.
  - Después `turnos_view.py`:
    - sin columna Acciones ni `_on_tree_click`;
    - `TablaConAcciones` con Atender / Cancelar turno / No asistió y la disponibilidad por `turno_con_acciones`;
    - `activar_colores_por_estado` y etiqueta por estado en cada fila;
    - listas "Fecha:" y "Estado:" de solo lectura en la fila de Programar y Refrescar;
    - aviso de error y recarga cuando Cancelar o No asistió fallan (RF-9).
  - Hecho cuando:
    - pasa la parte de Turnos del test: botones y orden, columnas sin "Acciones", un clic no dispara acciones, habilitación con un turno de cada estado y uno pasado, Enter y Supr, error de Cancelar → `showerror` y recarga, etiquetas de color (estado desconocido sin etiqueta), filtros que arrancan en Hoy/Programados y piden el par de valores correcto;
    - los tests están en verde;
    - a mano, contra `turnero-mysql` con turnos futuros generados:
      - Tab llega a los botones habilitados y la barra espaciadora los activa;
      - Enter abre Atender y, al cerrarlo, el foco vuelve a la tabla; Supr y "No" dejan la fila elegida;
      - cancelar con el filtro "Programados" deja la tabla sin fila elegida;
      - color del texto leído en una fila normal, una elegida y una bajo el mouse;
      - cada combinación de filtros muestra los mismos turnos que antes;
      - la fila de filtros, la barra y todas las columnas se ven completas en 1100×640 y en la ventana maximizada del equipo (150 %).

- [ ] **T9. Pacientes, Médicos y Especialidades: barra de acciones y búsqueda en una fila.** RF-1, RF-2, RF-4, RF-7, RF-11, RF-12, RF-22, RF-23
  - Primero, la parte de estas tres vistas de `tests/test_vistas_secciones.py`, que falla.
  - Después, en las tres vistas:
    - sin columna Acciones ni `_on_tree_click`;
    - `TablaConAcciones` con las acciones de RF-1 y las funciones de hoy;
    - la búsqueda (y en Médicos el filtro por especialidad y "↻ Todas") en el recuadro de Crear y Refrescar, sin su `LabelFrame`;
    - en Médicos, el contador a la derecha de la barra.
  - Medir con `winfo_reqwidth()` cada fila en 1100×640 y achicar en el orden del plan (diseño 4) solo si no entra; revisar la altura de cada tabla para la ventana maximizada del equipo (1280×720).
  - Hecho cuando:
    - pasa la parte de estas vistas del test: botones y orden, columnas sin "Acciones", un clic no dispara acciones, Enter y Supr llaman al diálogo o a la confirmación de cada sección, búsqueda en el mismo recuadro que Crear, `al_mostrar` de Médicos vuelve a "Todas";
    - los tests están en verde;
    - a mano, contra `turnero-mysql`: Modificar, Historial (también un paciente sin historial) y Dar de baja en las tres secciones, con el botón y con el teclado, con los mismos diálogos y mensajes de antes; modificar un paciente deja la misma fila elegida; Tab recorre la barra; buscar, Limpiar, el filtro de Médicos y Refrescar funcionan como antes; fila y barra completas en 1100×640 y en la ventana maximizada del equipo (150 %).

- [ ] **T10. Cierre: comprobación de `hospital_db`, recorrido completo y documentación.** RF-23, RF-29, RF-30, RF-31
  - La migración en `hospital_db` ya se corrió (2026-12-04, después de T4): comprobar que la app abre contra ella con las especialidades en las listas.
  - Recorrido de RF-31 contra `turnero-mysql`: programar, atender con receta, cancelar y marcar inasistencia; alta, modificación y baja de paciente, médico y especialidad; historial; Alt+1 a Alt+5.
  - RF-23 en los dos casos, en el equipo al 150 % sin cambiar resolución ni escala (ventana achicada al mínimo, que la app ve de 1100×640, y maximizada, que ve 1280×720), con una captura por sección en cada caso. RF-31: RF-19 de la 001 con la ventana maximizada en el equipo, en las cinco secciones.
  - RF-30: búsqueda de borrados sobre especialidades en el código y revisión de `create.sql`.
  - Documentación:
    - `docs/domain.md`: baja de especialidades (sin médicos activos) y cancelar/inasistencia manual registrados en `cambio_estado`;
    - `docs/constitution.md`: principio 9 con las especialidades;
    - `docs/architecture.md`: deuda 2 (de 7 a 5 archivos), `data/database.py` usada por 5 pantallas, `widgets/tabla_acciones.py`, y deuda nueva: Programar, Atender y la inasistencia automática no escriben en `cambio_estado`;
    - `docs/glosario.md`: "Transacción", "Migración (de base de datos)" y "Baja lógica" con su archivo;
    - `specs/001-base-visual/spec.md` y `plan.md`: "spec 002" → "spec 005" para los colores de horario;
    - `docs/historial/AAAA-MM-DD-tablas-acciones.md`.
  - Hecho cuando:
    - la app abre contra `hospital_db` con las especialidades en las listas;
    - el recorrido no muestra diferencias de comportamiento ni tracebacks;
    - las 8 capturas de RF-23 y las 5 de RF-19 de la 001 muestran todo sin cortes ni desplazamiento a los costados;
    - la búsqueda no encuentra ningún borrado de especialidades;
    - los tests están en verde y la spec puede pasar a "implementada".

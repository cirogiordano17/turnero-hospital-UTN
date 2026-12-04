# MEMORY.md — Turnero médico

## Estado actual
- 2026-12-03: adoptado el flujo con specs (`AGENTS.md`, `manifest.md`, constitución, dominio, arquitectura, glosario, ADR-001, agentes, comandos y skills). Detalle en `docs/historial/2026-12-03-adopcion-harness.md`.
- 2026-12-03 `/feature` script de la base hecho y commiteado: `create.sql` e `inserts.sql` ahora en git, esquema completo (incluye `contactos_paciente`), datos ficticios con contactos `@example.com`, `SET NAMES utf8mb4`, `compose.yaml` (`turnero-mysql`, crea la base sola) y `tests/test_esquema.py`. Verificado desde cero en el puerto 3307: 15 tablas, 3 vistas, acentos bien, la app abre. Tests 56/56. Detalle en `docs/historial/2026-12-03-script-base.md`.
- 2026-12-03 `/feature` código viejo: borrados `models/`, `gestores/` y `main.py` (38 archivos; último commit que los tiene: `789e704`). Antes se comprobó que los 67 módulos vivos importan con esos paquetes bloqueados. Nuevo `tests/test_imports.py` (un test por módulo). Tests 128/128, la app abre. Detalle en `docs/historial/2026-12-03-codigo-viejo.md`.
- 2026-12-03 `/feature` limpieza chica: borrados `turnos_pacientes.*` y `__init__.py` de la raíz; `config_db()` en `boundary/persistence/database.py` es la única fuente de conexión y `data/database.py` la usa (antes: 127.0.0.1:3306 y 1234 fijos, más el texto de conexión en 13 llamadas de 6 pantallas y en `generar_turnos.py`). Tests 132/132 (`pytest` y `python -m pytest`); verificado con `DB_PORT=3307`. Detalle en `docs/historial/2026-12-03-limpieza-chica.md`.
- 2026-12-03 spec 001 T1 hecha (prueba en carpeta temporal fuera del repo, Python 3.13.7, Tk 8.6.15): pip resolvió ttkbootstrap 2.2.7 y Pillow 13.0.0 (pide `pillow>=10,<14`; la 12.2.0 ya instalada cumple). Funciona: tema "clinica_serena" con la paleta, Treeview con fila seleccionada (#D7ECEE) y bajo el mouse (#EEF3F5, con tag + `<Motion>`), `DateEntry(date_format="%Y-%m-%d").get_date()` (devuelve `datetime`, no `date`), botón principal a #0B3B4F en `hover`/`pressed`, color de foco fijable y segunda ventana raíz. Verificado con valores leídos, píxeles de una captura y la captura misma.
- Hallazgos de T1 para T4/T9 anotados en `tasks.md` (estados `hover` y no `active`, foco blanco en botones rellenos, destructivo con hover fuera de la paleta si no se mapea, `.date()` en el filtro de fechas).
- 2026-12-03 spec 001 T2 hecha: ADR-002 (`docs/decisions/002-ttkbootstrap.md`, aceptado) con ttkbootstrap 2.2.7, alternativas descartadas y hallazgos de T1; fila sumada en el README de decisiones. Sin cambios de código.
- 2026-12-03 spec 001 T3 hecha: `frontend/styles/paleta.py` (paleta, pares de texto y de foco, colores provisorios de horario, fuentes y `contraste()` WCAG 2.1, sin Tkinter) y `tests/test_paleta.py`. Tests 153/153. Sin commitear.
- 2026-12-03 spec 001 T4 hecha: ttkbootstrap 2.2.7 instalado; `theme.py` con el tema "clinica_serena" (sin sv-ttk), estados de botones y `activar_fila_bajo_mouse`; `main_window.py` con la ventana de ttkbootstrap (`high_dpi=False` para no cortar columnas con escala 150 %). Tests 156/156. Sin commitear. Ojo: `take_screenshots.py` (ignorado por git) todavía llama a `setup_theme`, que ya no existe.
- 2026-12-03 spec 001 T5 hecha: barra lateral, encabezado (sección y fecha dd/mm/aaaa) y atajos Alt+1 a Alt+5 con `MarcoPrincipal` en `main_window.py` (vistas construidas al abrir y alternadas con `tkraise`). Tests 163/163, ninguno salteado. Verificado en la app real con teclas reales: atajos, filtro de Turnos conservado y campo sin texto extra. Sin commitear.
- 2026-12-03 spec 001 T6 hecha: ventana maximizada con mínimo 1100×640 (`tamano_minimo`), tabla de Turnos dentro de su recuadro (10 filas) y Reportes sin título propio. Tests 164/164. RF-19 medido con ventana de 96 ppp de 697 de alto: Turnos y Reportes entran; Médicos se pasa 16 px (para T7/T10). Sin turnos futuros Programados en la base para probar Acciones con uno real. Sin commitear.
- 2026-12-03 spec 001 T7 hecha: `tests/test_fijados.py` (colores y fuentes fijados, con `ast`); vistas, `scrollable_frame.py` y los seis diálogos de alta/modificación con la paleta y Segoe UI, principales `primary`, fila bajo el mouse en las cuatro tablas; botón deshabilitado y botón sin rol con colores de la paleta en `theme.py`; Médicos entra en 1366×768 (pide 617 de 627). Tests 207 + 8 fallas esperadas: `PENDIENTES` = diálogos de turnos (T8) y de reportes (T9). Commiteada.
- 2026-12-03 spec 001 T8 hecha: diálogos de turnos (Programar, Atender, Agregar receta/medicamento, Historial) con la paleta y Segoe UI, principales `primary`, fila bajo el mouse en las tablas de receta, atención e historial; `OPCIONES_LISTA` en `theme.py` para las listas de Programar. Tests 211 + 4 fallas esperadas (`PENDIENTES` = solo los 4 de reportes, T9). Verificado en la base descartable `turnero-mysql` (puerto 3307): programar, atender con receta, PDF e historial funcionan igual. Commiteada.
- 2026-12-04 spec 001 T9 hecha: diálogos de reportes con la paleta, `DateEntry` de ttkbootstrap; ningún .py importa tkcalendar ni sv_ttk; sacado de AGENTS/manifest. Arreglados además el alto del filtro y los clics en el calendario. Tests 217/217, sin xfail. Verificado con clics reales: calendario, 4 reportes (24/6 filas, igual que antes) y fila bajo el mouse en las dos tablas. Commiteada (a8d0fa0).
- 2026-12-04 spec 001 T10 hecha, spec 001 implementada: recorrido RF-20 restante bien en `turnero-mysql`; RF-13 con Tab encontró dos fallas, arregladas con test (secciones ocultas recibían el foco: `mostrar` usa `grid_remove`; borde de foco en tablas en `theme.py`); RF-19 verificado con la pantalla en 1366×768 al 100 %. Docs: glosario, arquitectura, `docs/historial/2026-12-04-base-visual.md`. Tests 219/219. Commiteada (bcab324).
- 2026-12-04 spec 002 T1 hecha: `turno_con_acciones(estado, fecha, hoy)` y `ahora` opcional en `Turno.cancelar`/`marcar_inasistencia` (llega a `CambioEstado`); tests nuevos en `TestTurno`. Solo `entities/turno.py` y `tests/test_entities.py`. Tests 221/221. Commiteada (`ddfb2bf`).
- 2026-12-04 spec 002 T2 hecha: Cancelar y No asistió pasan por `Turno` y guardan estado y fila de `cambio_estado` juntos (`Database.ejecutar_en_transaccion`, `TurnoDAO.cambiar_estado_con_registro`, `GestorTurno._cambiar_estado`/`_a_hora`, `TurnoController.cancelar_turno`/`registrar_inasistencia`); salen `cambiar_estado` y `cambiar_estado_turno`; `turnos_view.py` solo cambia las dos llamadas. Tests 227/227. Verificado con clics reales en `turnero-mysql` (turnos 881 cancelado y 1527 inasistencia, cada uno con su fila en `cambio_estado`). Sin commitear.
- El contenedor viejo `hospital_db` del usuario sigue con sus datos; pasar a `turnero-mysql` es opcional (mismo puerto: uno a la vez).

## Decisiones
- `AGENTS.md` es la fuente de reglas; `CLAUDE.md` solo lo importa.
- Tomadas por defecto el 2026-12-03, revisables:
  - Frontend (confirmado por el usuario tras la auditoría `ux-ui`, 4/10): ttkbootstrap (no CustomTkinter: no tiene tabla; ttkbootstrap reemplaza sv-ttk y tkcalendar), dirección visual "Clínica serena" (barra lateral, paleta petróleo, Segoe UI, AA). Lleva ADR y prueba técnica con Python 3.13.
  - "DAO" se queda: en el código es Data Access Object; el título "Hospital DAO" no se cambia (decisión del usuario).
  - Roles: recepción (programa/cancela turnos, ABM de pacientes y médicos) y médico (su agenda, atención, recetas). Si el login aplica también al escritorio se define en la spec de la API.
  - Baja lógica en lugar de borrado (constitución, punto 9).
  - Consultas con LLM: solo lectura en la primera versión.
  - Datos de ejemplo: se reemplazan laboratorios reales y emails que no sean ficticios.

## Próximos pasos (backlog, en orden)
1. ~~Script de la base~~ hecho y commiteado.
2. ~~Código viejo~~ hecho.
   - ~~Limpieza chica~~ hecha. Queda: `reports/` sin uso (deuda 9); que la app falle con mensaje claro si falta `.env` (anotado para la API; hoy usa `1234` por decisión del usuario).
3. `/sdd` rediseño del frontend en 6 specs: 001 base visual (spec y plan aprobados 2026-12-03; 10 tareas; implementada y commiteada), 002 tablas y acciones (RF-1 a RF-31 y RNF-1 a RNF-3; spec, plan y tareas aprobados 2026-12-04; 10 tareas; T1 hecha y commiteada; T2 hecha (sin commitear); próxima: T3. Ojo: desde T5 la app contra `hospital_db` muestra listas de especialidades vacías hasta correr la migración 001 en T10), 002 tablas y acciones, 003 diálogos y feedback, 004 SQL de pantallas a `control/` (deuda 2), 005 Programar/Atender turno, 006 Inicio y reportes.
   - Hallado en la auditoría, fuera de lo visual: Especialidades se borra con `DELETE` (contra el principio 9); el ID de paciente se carga a mano.
4. `/sdd` API REST sobre los gestores con autenticación y roles (ADR por dependencias).
5. `/sdd` consultas en lenguaje natural con la API de Claude: sin SQL generado, operaciones cerradas, sin datos personales al modelo, defensa contra prompt injection con tests.
6. (opcional) `/sdd` rendimiento MySQL: índices medidos con EXPLAIN, evaluar pool de conexiones.
- Al cerrar todo: sección "Cómo trabajé" en el README y sección "Integrantes" (pedir al usuario los nombres como deben figurar).
- Una tarea por sesión; ninguna se cierra con tests en rojo.

## Errores a evitar
- Escribir SQL fuera de `boundary/persistence/`.
- Escribir rutas locales o datos personales en archivos versionados.
- Correr un `.sql` sin `SET NAMES utf8mb4`: los acentos quedan como "GonzÃ¡lez".
- Usar la conexión compartida de `boundary/` desde pantallas que abren y cierran conexión: el hilo de recordatorios usa la misma y se la pueden cerrar en medio de una consulta.

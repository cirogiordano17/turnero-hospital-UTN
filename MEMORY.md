# MEMORY.md — Turnero médico

## Estado actual
- 2026-12-03: adoptado el flujo con specs (`AGENTS.md`, `manifest.md`, constitución, dominio, arquitectura, glosario, ADR-001, agentes, comandos y skills). Detalle en `docs/historial/2026-12-03-adopcion-harness.md`.
- 2026-12-03 `/feature` script de la base hecho y commiteado: `create.sql` e `inserts.sql` ahora en git, esquema completo (incluye `contactos_paciente`), datos ficticios con contactos `@example.com`, `SET NAMES utf8mb4`, `compose.yaml` (`turnero-mysql`, crea la base sola) y `tests/test_esquema.py`. Verificado desde cero en el puerto 3307: 15 tablas, 3 vistas, acentos bien, la app abre. Tests 56/56. Detalle en `docs/historial/2026-12-03-script-base.md`.
- 2026-12-03 `/feature` código viejo: borrados `models/`, `gestores/` y `main.py` (38 archivos; último commit que los tiene: `789e704`). Antes se comprobó que los 67 módulos vivos importan con esos paquetes bloqueados. Nuevo `tests/test_imports.py` (un test por módulo). Tests 128/128, la app abre. Detalle en `docs/historial/2026-12-03-codigo-viejo.md`.
- 2026-12-03 `/feature` limpieza chica: borrados `turnos_pacientes.*` y `__init__.py` de la raíz; `config_db()` en `boundary/persistence/database.py` es la única fuente de conexión y `data/database.py` la usa (antes: 127.0.0.1:3306 y 1234 fijos, más el texto de conexión en 13 llamadas de 6 pantallas y en `generar_turnos.py`). Tests 132/132 (`pytest` y `python -m pytest`); verificado con `DB_PORT=3307`. Detalle en `docs/historial/2026-12-03-limpieza-chica.md`.
- 2026-12-03/04 spec 001 base visual implementada y commiteada (T1 a T10, último `bcab324`): ttkbootstrap 2.2.7 (ADR-002), `paleta.py` con `contraste()`, tema "clinica_serena" en `theme.py`, barra lateral y Alt+1 a Alt+5 en `MarcoPrincipal`, mínimo 1100×640, `DateEntry` de ttkbootstrap (sin tkcalendar ni sv_ttk), `tests/test_fijados.py`. Verificada con clics y teclas reales en `turnero-mysql` y en 1366×768 al 100 %. Detalle en `docs/historial/2026-12-04-base-visual.md` y en `specs/001-base-visual/tasks.md`.
- Pendiente menor de la 001: `take_screenshots.py` (ignorado por git) todavía llama a `setup_theme`, que ya no existe.
- 2026-12-04 spec 002 T1 hecha: `turno_con_acciones(estado, fecha, hoy)` y `ahora` opcional en `Turno.cancelar`/`marcar_inasistencia` (llega a `CambioEstado`); tests nuevos en `TestTurno`. Solo `entities/turno.py` y `tests/test_entities.py`. Tests 221/221. Commiteada (`ddfb2bf`).
- 2026-12-04 spec 002 T2 hecha: Cancelar y No asistió pasan por `Turno` y guardan estado y fila de `cambio_estado` juntos (`Database.ejecutar_en_transaccion`, `TurnoDAO.cambiar_estado_con_registro`, `GestorTurno._cambiar_estado`/`_a_hora`, `TurnoController.cancelar_turno`/`registrar_inasistencia`); salen `cambiar_estado` y `cambiar_estado_turno`; `turnos_view.py` solo cambia las dos llamadas. Tests 227/227. Verificado con clics reales en `turnero-mysql` (turnos 881 cancelado y 1527 inasistencia, cada uno con su fila en `cambio_estado`). Commiteada (`ccee5a8`).
- 2026-12-04 spec 002 T3 hecha: columna `activo` en `especialidad` (`create.sql` y `data/sql/migrations/001_especialidad_activo.sql`); `EspecialidadDAO` sin `eliminar` (`listar_activas`, `buscar_por_nombre`, `contar_medicos_activos`, `dar_de_baja`, `insertar` con ID); `GestorEspecialidad` con alta, modificación y baja de RF-24/25/28; `tests/test_gestor_especialidad.py`. Tests 244/244. Migración corrida solo en `turnero-mysql`: 7 especialidades antes y después, las 7 activas. Commiteada (`61b7454`).
- 2026-12-04 spec 002 T4 hecha: `EspecialidadesController` delega en `GestorEspecialidad` (sin SQL ni `data/database.py`); Eliminar pasa a `_dar_de_baja_especialidad` con los textos de la spec; `tests/test_sin_borrado_especialidad.py` (RF-30 y estructura). Tests 247/247. Verificada con la pantalla real contra `turnero-mysql` (creadas ahí 992 y 993, dadas de baja). Commiteada (`eba6ad0`).
- 2026-12-04 spec 002 T5 hecha y commiteada (`35a00bc`): las listas de especialidades (filtro de Médicos, Crear médico, Programar turno) traen solo las activas por el controlador (`GestorMedico`/`MedicosController.listar_especialidades_activas`, `TurnoDAO.listar_especialidades` con `activo = 1`), sin SQL de `Especialidad` en `frontend/`; `MarcoPrincipal.mostrar` llama a `al_mostrar()` y Médicos vuelve el filtro a "Todas" si la elegida se dio de baja. Tests 250/250. Verificado en la app contra `turnero-mysql` (creados: especialidad 994 dada de baja y turno 1455 Programado con ella, luego Cancelado). Detalle en `tasks.md`.
- 2026-12-04 spec 002 T6 hecha y commiteada (`8ca5663`): 4 colores de estado en `PALETA`, `COLORES_ESTADO_TURNO` y `PARES_ESTADO_TURNO` (12 pares ≥ 4,5:1) en `paleta.py`; `Estados.Treeview` (sin color de texto para `selected`), `activar_colores_por_estado` y `etiqueta_estado` en `theme.py`. Tests 253/253. Píxeles leídos en ventana de prueba (1366×768 al 100 %): cada estado conserva su color en fila normal, elegida y bajo el mouse. Ojo T8: `ttkbootstrap.Treeview(style=...)` descarta el estilo; usar `ttk.Treeview` o `configure`.
- 2026-12-04 spec 002 T7 hecha (sin commitear): `frontend/widgets/tabla_acciones.py` (`Accion` y `TablaConAcciones`: barra, habilitación, Enter/Supr, recarga con la misma fila, foco) y `tests/test_tabla_acciones.py` (25). La ventana raíz de los tests pasó a `conftest.py` (una por corrida, más `visible`): con una por archivo, la segunda fallaba a veces en Windows. Tests 280/280, sin salteados. En Windows, Enter y Supr del numérico llegan como `Return`/`Delete` (probado con teclas reales). Ninguna vista la usa todavía.
- 2026-12-04 migración 001 corrida en `hospital_db` a pedido del usuario (después de T4): 6 especialidades antes y después, todas activas; asignaciones y turnos sin cambios; copia previa de la tabla fuera del repo. Referencia de tamaño de la 002 aprobada: pantalla del equipo (1920×1080 al 150 %, la app ve 1280×720), ya no 1366×768.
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
3. `/sdd` rediseño del frontend en 6 specs: 001 base visual (spec y plan aprobados 2026-12-03; 10 tareas; implementada y commiteada), 002 tablas y acciones (RF-1 a RF-31 y RNF-1 a RNF-3; spec, plan y tareas aprobados 2026-12-04; 10 tareas; T1 a T6 hechas y commiteadas (T6 `8ca5663`); T7 hecha sin commitear; próxima: T8, Turnos con la barra de acciones), 003 diálogos y feedback, 004 SQL de pantallas a `control/` (deuda 2), 005 Programar/Atender turno, 006 Inicio y reportes.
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

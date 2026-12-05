# 2026-12-04 — Spec 002 tablas y acciones (cierre)

Spec, plan y tareas en `specs/002-tablas-acciones/`. El detalle de cada tarea (resultado, decisiones y lo visto de paso) está en `tasks.md`.

## Qué se hizo (T1 a T9)
- Cancelar turno y No asistió pasan por los estados de `Turno` y guardan el estado nuevo y su fila en `cambio_estado` en una sola transacción (`GestorTurno._cambiar_estado`, `TurnoDAO.cambiar_estado_con_registro`, `Database.ejecutar_en_transaccion`).
- Especialidades con baja lógica: columna `activo` (`create.sql` y `data/sql/migrations/001_especialidad_activo.sql`), `GestorEspecialidad` con alta, modificación y baja (rechazada si hay médicos activos), `EspecialidadesController` sin SQL y sin ningún `DELETE`. Las listas donde se elige especialidad muestran solo las activas.
- Cuatro colores de estado del turno en `frontend/styles/paleta.py` (12 pares con contraste AA) y estilo `Estados.Treeview` en `theme.py`.
- `frontend/widgets/tabla_acciones.py`: barra de acciones sobre la fila elegida, con Enter (acción principal) y Supr (baja), botones deshabilitados sin fila o sin acción posible, y la misma fila elegida después de recargar. La usan Turnos, Pacientes, Médicos y Especialidades, ya sin la columna "Acciones".
- Turnos: filtros Fecha y Estado en dos listas en una fila; texto de cada fila con el color de su estado. Pacientes, Médicos y Especialidades: búsqueda en la fila de Crear y Refrescar.
- `theme.py` devuelve la barra espaciadora a todos los botones (`_devolver_barra_espaciadora`): ttkbootstrap 2.2.7 se la quitaba al crear la ventana y RF-14 la pide. Decisión del usuario; Enter sigue andando.

## Decisiones
- Barra espaciadora: se vuelve a atar en `theme.py` en lugar de cambiar RF-14 a Enter, porque es lo que se espera en un programa de escritorio y en la tabla Enter ya es la acción principal.
- Médicos: para que la fila de búsqueda entre en la ventana mínima se aplicaron los dos pasos del plan (campos más angostos y rótulos "Buscar:" y "Especialidad:") y, fuera del plan, márgenes más chicos en esa fila: pide 901 de 910 px.
- Los datos que reciben los diálogos salen de los valores de la fila elegida, con el identificador como número. El teléfono llega como texto y ya no pierde un 0 inicial.

## Verificación (T10)
- `python -m pytest tests/ -q`: 328/328.
- `hospital_db` (migración 001 corrida antes): la app abre y las 6 especialidades están en la tabla, el filtro de Médicos, Crear médico y Programar turno. La prueba fue solo de lectura: se anularon los recordatorios y la inasistencia automática del script de prueba, que escriben en la base al abrir.
- Recorrido de RF-31 contra `turnero-mysql`, con teclas reales en la ventana principal y en los cuadros del sistema (los campos de los diálogos se llenaron desde el script de prueba y sus botones se activaron con `invoke()`): Alt+1 a Alt+5; alta y modificación de especialidad, médico (con la especialidad nueva) y paciente; baja de especialidad rechazada con un médico activo; programar un turno (1401), atenderlo con una receta y generar el PDF; historial; cancelar (1009) y No asistió (1456); bajas de médico, especialidad y paciente. En la base: 1401 Atendido con historial y receta, 1009 y 1456 con su fila en `cambio_estado`, los tres registros de prueba con `activo = 0`. Sin tracebacks.
- RF-23 y RF-19 de la 001 en el equipo con la pantalla en 1920×1080 al 150 % (la app ve 1280×720): maximizada, la sección mide 1114×579 y las cinco entran (Médicos, la más ancha, pide 925×480); restaurada al mínimo (la app la ve de 1100×640) la sección mide 934×570 y las cuatro tablas de sección entran (columnas 896 en una tabla de 900). Nueve capturas revisadas: fila de filtros o búsqueda, barra y columnas completas, sin desplazamiento a los costados.
- RF-30: en el código el único `DELETE` es sobre `Agenda`; `especialidad` no apunta a ninguna tabla, así que ningún borrado en cascada llega a ella.

## Pendiente para otras specs
- Programar, atender y la inasistencia automática todavía no guardan su fila en `cambio_estado` (deuda 10 de `docs/architecture.md`).
- Al abrir, la app escribe en la base (inasistencia automática al cargar Turnos) y arranca los recordatorios por email. Hay que tenerlo en cuenta antes de abrirla contra una base con datos reales.
- La baja de paciente muestra el aviso de éxito aunque el controlador responda error (ya pasaba antes).
- Atender, Programar, Agregar receta, Médicos y Reportes siguen con SQL en `frontend/` (deuda 2, spec 004).

## Después de la validación
- Validada RF por RF por el revisor: 328/328 tests, ningún RF sin cubrir. El usuario la probó a mano contra `turnero-mysql` y la spec pasó a "implementada".
- Visto en esa prueba (ya estaba antes de la spec 002, código del 2025-11-30): en Programar turno, la grilla de horarios ata la rueda del mouse a toda la app al entrar el mouse y la suelta al salir (`programar_turno_dialog.py:329-333`). Si la grilla se cierra con el mouse encima, cada giro de la rueda imprime un `TclError` en la consola. Spec 005.
- Con la escala de Windows al 150 % la app se ve algo borrosa: `run_app` crea la ventana con `high_dpi=False` (`frontend/main_window.py`), así que Windows agranda la imagen de la ventana entera. Se eligió así en la spec 001 porque con `high_dpi=True` los textos crecen pero los anchos fijos en píxeles no, y las columnas quedan cortadas. Pendiente para una spec futura.

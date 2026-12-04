# 2026-12-04 — Spec 001 base visual (cierre)

Spec, plan y tareas en `specs/001-base-visual/`. El detalle de cada tarea (resultado, decisiones y lo visto de paso) está en `tasks.md`.

## Qué se hizo (T1 a T9)
- ttkbootstrap 2.2.7 reemplaza a sv-ttk y tkcalendar (ADR-002, `docs/decisions/002-ttkbootstrap.md`).
- `frontend/styles/paleta.py`: paleta, pares de texto y de foco, fuentes y `contraste()`; `frontend/styles/theme.py`: tema "clinica_serena", estados de botones y fila bajo el mouse en las tablas.
- `frontend/main_window.py`: barra lateral, encabezado con la sección y la fecha, atajos Alt+1 a Alt+5, ventana maximizada con mínimo 1100×640.
- Pantallas y diálogos con colores y fuentes de la paleta; `tests/test_fijados.py` falla si un archivo de `frontend/` fija un color o una fuente por su cuenta.

## Qué se encontró y arregló en T10
- Tab llevaba el foco a botones de secciones que no se veían: las cinco secciones estaban en la misma celda y la activa se traía adelante (`tkraise`), así que las de atrás seguían recibiendo el foco. Ahora `MarcoPrincipal.mostrar` saca de la grilla las otras secciones (`grid_remove`): siguen construidas y conservan sus filtros. Test `test_solo_la_activa_esta_a_la_vista`.
- La tabla con el foco no cambiaba el borde. Ahora pasa al color de foco (#0F6E78), como los campos. Test `test_foco_en_tabla`.

## Decisión
- Elegido: sacar de la grilla las secciones que no se ven. Descartado: dejarlas tapadas y marcar cada botón con `takefocus=0`, porque habría que recorrer todas las pantallas y cualquier botón nuevo volvería a fallar.

## Verificación
- `python -m pytest tests/ -q`: 219/219.
- Recorrido de RF-20 con clics reales: en T8, programar, atender con receta, PDF e historial; en T9, los cuatro reportes con los mismos datos que antes; en T10, contra la base descartable `turnero-mysql`, cancelar un turno, marcar inasistencia y alta y modificación de paciente, médico y especialidad (cada cambio leído en la base).
- RF-13 con Tab real: 25 Tab en cada sección sin salir de la sección visible; borde de foco en campo, tabla y botón principal visto en capturas.
- RF-19 con la pantalla en 1366×768 al 100 %, app maximizada: la sección tiene 1200×627 y piden Turnos 1028×534, Pacientes 938×607, Médicos 998×617, Especialidades 788×607 y Reportes 434×308. Las cinco capturas muestran todo sin cortes y sin barras de desplazamiento salvo las de las tablas.

## Pendiente para otras specs
- Tab en Dirección y Descripción escribe un tabulador en vez de pasar al campo siguiente (así funciona el campo de varias líneas de Tk; ya pasaba antes). Spec 003.
- Horario "7:00: - 7:30:" en el listado de turnos por médico y calendario en inglés (ya pasaban antes). Spec 002 o 003.
- Con la escala 150 % del equipo de desarrollo, "Baja" y "Dar de Baja" quedan cortados en Pacientes y Médicos, y algunos diálogos quedan debajo de la barra de tareas. Spec 002 y 003.

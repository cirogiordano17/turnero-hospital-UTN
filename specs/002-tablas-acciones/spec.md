# Spec 002 — Tablas y acciones
Estado: implementada

## Contexto y objetivo
Segunda spec del rediseño de la interfaz. La spec 001 armó la base visual (barra lateral, paleta, tipografía, tamaño de ventana) y dejó para esta las tablas: acciones visibles y accesibles por teclado, colores por estado del turno y filtros compactos.

Por qué hace falta (verificado en el código y en la app):
- Las acciones de las cuatro tablas son texto dentro de una columna "Acciones": Turnos (Atender | Cancelar | No asistió), Pacientes (Modificar | Historial | Baja), Médicos (Modificar | Dar de Baja) y Especialidades (Modificar | Eliminar). La acción se elige según en qué tercio o mitad de la celda cae el clic. No hay forma de usarlas con el teclado.
- En una ventana de 1100×640 la columna "Acciones" de Turnos queda fuera de la vista: las columnas suman 990 de ancho y la tabla mide 908, así que "No asistió" no se ve hasta agrandar la ventana. Con la escala de pantalla del equipo de desarrollo (150 %), "Baja" y "Dar de Baja" también quedan cortados en Pacientes y Médicos.
- En Turnos, la columna muestra "— | — | —" en los turnos pasados o en estado Atendido, Cancelado o Inasistencia, y un clic ahí no hace nada; no hay ninguna señal de que la acción no está disponible.
- Cancelar y No asistió cambian el estado del turno directamente en la base, sin pasar por las reglas del turno que describe el dominio.
- Los estados del turno solo se distinguen por la palabra escrita en la columna Estado.
- En Turnos, los filtros ocupan dos recuadros, uno debajo del otro: Fecha (Hoy, Próximos, Todos) y Estado (Todos, Programados, Atendidos, Cancelados, Inasistencia). En Pacientes, Médicos y Especialidades, la búsqueda está en un recuadro propio, debajo de los botones Crear y Refrescar.
- "Eliminar" en Especialidades borra el registro de la base (si la especialidad no tiene médicos asignados, contando también los dados de baja). Eso choca con el principio 9 de la constitución: los datos no se borran, se dan de baja. Además, las consultas de especialidades se hacen desde las pantallas, contra el principio 2.

Objetivo: que cada acción se vea como un botón, se pueda usar con el mouse o con el teclado y muestre cuándo no está disponible; que el estado de un turno se reconozca de un vistazo; que los filtros ocupen menos lugar; y que la baja de especialidades deje de borrar datos.

## Usuarios
Personal administrativo de la clínica, que usa la app muchas horas por día. No hay login ni roles.

## Historias de usuario
- HU-1. Como administrativo, quiero ver las acciones de cada tabla como botones y saber cuáles se pueden usar con la fila elegida, para no hacer clic a ciegas.
- HU-2. Como administrativo, quiero atender, cancelar, modificar o dar de baja con el teclado, para trabajar sin soltar el teclado.
- HU-3. Como administrativo, quiero reconocer el estado de cada turno por su color, para ubicar rápido los pendientes.
- HU-4. Como administrativo, quiero filtros que ocupen una sola fila, para ver más filas de la tabla.
- HU-5. Como administrativo, quiero que dar de baja una especialidad no borre sus datos, para conservar el historial de turnos.

## Definiciones
- **Tabla de sección:** la tabla principal de Turnos, Pacientes, Médicos y Especialidades. No incluye las tablas de los diálogos ni de los reportes.
- **Fila elegida:** la fila seleccionada de una tabla de sección (con clic o con el teclado). Se pinta con el color "Fila seleccionada en tablas" de la paleta (#D7ECEE).
- **Misma fila:** la fila con el mismo identificador (número de turno, número de paciente, matrícula del médico o ID de especialidad), aunque haya cambiado de lugar en la tabla.
- **Barra de acciones:** fila de botones arriba de una tabla de sección que actúan sobre la fila elegida.
- **Acción principal:** Atender en Turnos; Modificar en Pacientes, Médicos y Especialidades.
- **Acción de baja:** Cancelar turno en Turnos; Dar de baja en Pacientes, Médicos y Especialidades.
- **Recarga de la tabla:** cada vez que la tabla de sección vuelve a llenarse: después de una acción, al cerrar un diálogo de alta, modificación o atención (se haya guardado o no), con Refrescar, con Limpiar, al cambiar un filtro y al escribir en la búsqueda.
- **Dar de baja una especialidad:** marcarla como inactiva sin borrarla de la base, como ya se hace con pacientes y médicos.
- **Turno con acciones:** turno en estado Programado con fecha de hoy o posterior. Es la misma regla que usa hoy la tabla para mostrar u ocultar las acciones.
- **Reglas del turno:** las transiciones de estado que describe el dominio: un turno cambia de estado solo por sus transiciones permitidas, una transición inválida es un error y cada cambio queda registrado.

**Colores por estado del turno** (cuatro colores nuevos en la paleta "Clínica serena"; los propone el planificador y se aprueban con esta spec):

| Estado | Color del texto de la fila |
| --- | --- |
| Programado | #1F5FAD (azul) |
| Atendido | #1E6B3A (verde) |
| Cancelado | #B42318 (rojo, el mismo valor que Destructivo) |
| Inasistencia | #8A4B08 (ámbar oscuro) |

**Pares de texto y fondo nuevos** (contraste calculado a mano con la fórmula WCAG 2.1, redondeado; el test lo recalcula exacto):

| Texto | Sobre #FFFFFF (superficie) | Sobre #D7ECEE (fila elegida) | Sobre #EEF3F5 (fila bajo el mouse) |
| --- | --- | --- | --- |
| #1F5FAD | ≈ 6,4:1 | ≈ 5,2:1 | ≈ 5,7:1 |
| #1E6B3A | ≈ 6,5:1 | ≈ 5,3:1 | ≈ 5,8:1 |
| #B42318 | ≈ 6,6:1 | ≈ 5,4:1 | ≈ 5,9:1 |
| #8A4B08 | ≈ 6,8:1 | ≈ 5,5:1 | ≈ 6,1:1 |

**Textos** (lo que no figura acá conserva el texto de hoy, con sus símbolos):

| Lugar | Texto |
| --- | --- |
| Botones de la barra de acciones | Los de RF-1, sin símbolos |
| Rótulos de los filtros de Turnos | "Fecha:" y "Estado:" |
| Opciones de los filtros de Turnos | Las de hoy, con sus símbolos (por ejemplo, "📅 Hoy", "✓ Programados") |
| Rótulos de búsqueda | Los de hoy ("Buscar por nombre o ID:", "Buscar por nombre o matrícula:", "Filtrar por especialidad:", "Buscar por nombre:"). Solo si no entran según RF-23, pasan a "Buscar:" y "Especialidad:" |
| Confirmación de baja de especialidad | "¿Deseas dar de baja la especialidad '<nombre>'?" |
| Éxito de baja de especialidad | "✓ Especialidad '<nombre>' dada de baja correctamente" |
| Baja rechazada por médicos | "No se puede dar de baja. Hay <N> médico(s) activo(s) asignado(s)" |
| ID de una especialidad dada de baja | "Ya existe una especialidad dada de baja con ID <ID>" |
| Nombre de una especialidad dada de baja | "Ya existe una especialidad dada de baja con el nombre '<nombre>'" |

## Requisitos funcionales

### Barra de acciones
- RF-1: EL SISTEMA muestra arriba de cada tabla de sección una barra de acciones con estos botones, en este orden:
  - Turnos: Atender, Cancelar turno, No asistió.
  - Pacientes: Modificar, Historial, Dar de baja.
  - Médicos: Modificar, Dar de baja.
  - Especialidades: Modificar, Dar de baja.

  *Se comprueba:* abriendo cada sección.
- RF-2: EL SISTEMA no muestra la columna "Acciones" en ninguna tabla de sección, y un clic en una fila solo la elige: no dispara ninguna acción. *Se comprueba:* test que revisa las columnas de cada tabla; paso manual haciendo clic en distintas partes de una fila.
- RF-3: MIENTRAS un botón de la barra de acciones está habilitado, EL SISTEMA lo muestra así: Cancelar turno, No asistió y Dar de baja con el color destructivo (#B42318, texto #FFFFFF); Atender y Modificar como botón principal (#0F6E78, texto #FFFFFF); Historial como botón sin rol. MIENTRAS está deshabilitado, EL SISTEMA lo muestra con los colores de botón deshabilitado de la spec 001 (fondo #F5F7F8, borde #D9E2E7, texto #66717E), sea cual sea su rol. *Se comprueba:* test que revisa el estilo de cada botón; paso manual con un botón habilitado y uno deshabilitado.
- RF-4: CUANDO el usuario hace clic en un botón de la barra de acciones, EL SISTEMA hace con la fila elegida lo mismo que hoy hace el clic en esa parte de la columna "Acciones": abre el mismo diálogo o muestra la misma confirmación y los mismos mensajes. Excepciones: Cancelar turno y No asistió (RF-9) y Dar de baja en Especialidades (RF-24 a RF-30). *Se comprueba:* recorrido manual de cada acción en las cuatro secciones.
- RF-5: MIENTRAS ninguna fila está elegida, EL SISTEMA muestra deshabilitados todos los botones de la barra de acciones. *Se comprueba:* test que abre cada sección sin fila elegida y revisa el estado de los botones.
- RF-6: MIENTRAS la fila elegida de Turnos no es un turno con acciones, EL SISTEMA muestra deshabilitados Atender, Cancelar turno y No asistió. *Se comprueba:* test con un turno de cada estado (Programado de hoy, Programado futuro, Atendido, Cancelado, Inasistencia) y uno Programado con fecha pasada.
- RF-7: CUANDO el usuario elige una fila en Pacientes, Médicos o Especialidades, EL SISTEMA habilita todos los botones de la barra de acciones de esa sección. *Se comprueba:* test que elige una fila y revisa el estado de los botones.
- RF-8: EL SISTEMA permite elegir una sola fila por vez en cada tabla de sección. La elección cambia al elegir otra fila; no se quita salvo en una recarga (RF-17). *Se comprueba:* test que intenta elegir dos filas y revisa que queda una.

### Cancelar y marcar inasistencia
- RF-9: CUANDO el usuario confirma Cancelar turno o No asistió (con el botón o con Supr), EL SISTEMA cambia el estado del turno siguiendo las reglas del turno y deja registrado el cambio. Los textos de confirmación y de éxito son los de hoy. SI la transición no es válida para el estado que tiene el turno en la base (por ejemplo, porque pasó a Inasistencia mientras la tabla estaba abierta), ENTONCES EL SISTEMA no cambia nada, muestra un aviso de error con el motivo y recarga la tabla. *Se comprueba:* test sin base que cancela y marca inasistencia de un turno Programado y comprueba el estado nuevo y el cambio registrado; test con un turno Atendido que espera el error; paso manual.

### Teclado
- RF-10: MIENTRAS el foco está en una tabla de sección, las flechas, Inicio, Fin, RePág y AvPág se comportan como en cualquier tabla de la app. CUANDO alguna de esas teclas cambia la fila elegida, EL SISTEMA actualiza los botones de la barra de acciones (RF-5 a RF-7). *Se comprueba:* test que simula las flechas y revisa la fila elegida y los botones; paso manual.
- RF-11: MIENTRAS el foco está en una tabla de sección con una fila elegida, CUANDO el usuario presiona Enter (del teclado principal o del numérico), EL SISTEMA ejecuta la acción principal, igual que con un clic en su botón. *Se comprueba:* test que simula las dos teclas Enter en cada tabla; paso manual.
- RF-12: MIENTRAS el foco está en una tabla de sección con una fila elegida, CUANDO el usuario presiona Supr (del teclado principal o del numérico), EL SISTEMA ejecuta la acción de baja, con la misma confirmación de sí/no que el clic en su botón. *Se comprueba:* test que simula las dos teclas Supr en cada tabla; paso manual.
- RF-13: SI el botón de la acción está deshabilitado (RF-5, RF-6) cuando el usuario presiona Enter o Supr, ENTONCES EL SISTEMA no hace nada. *Se comprueba:* test con un turno Atendido y con la tabla sin fila elegida.
- RF-14: EL SISTEMA permite llegar con Tab a cada botón habilitado de la barra de acciones y activarlo con la barra espaciadora. El botón con foco muestra el indicador de foco de la spec 001. *Se comprueba:* paso manual con Tab en cada sección.
- RF-15: CUANDO se cierra el diálogo o la confirmación que abrió una acción de la barra (con el botón o con el teclado), EL SISTEMA devuelve el foco a la tabla de esa sección. *Se comprueba:* test que simula Supr, responde "No" y revisa el foco; paso manual con Enter, cerrando el diálogo de Modificar.

### Selección después de recargar
- RF-16: CUANDO hay una recarga de la tabla, EL SISTEMA deja elegida la misma fila que estaba elegida, si sigue en la tabla, y desplaza la tabla para que quede a la vista. Después de crear un paciente, médico o especialidad, la fila nueva no queda elegida: sigue la regla de la fila que estaba elegida antes. *Se comprueba:* test que recarga la tabla con la fila todavía presente y en otra posición; paso manual modificando un paciente.
- RF-17: SI la fila que estaba elegida ya no está en la tabla después de una recarga (por ejemplo, un turno cancelado con el filtro "Programados", o un paciente dado de baja), ENTONCES EL SISTEMA no deja ninguna fila elegida, muestra deshabilitados los botones (RF-5) y, si el foco estaba en la tabla, lo deja en la tabla. *Se comprueba:* test que recarga la tabla sin la fila; paso manual cancelando un turno con el filtro "Programados".

### Colores por estado del turno
- RF-18: EL SISTEMA muestra el texto de cada fila de la tabla de Turnos con el color de su estado (tabla "Colores por estado del turno") y sigue escribiendo el nombre del estado en la columna Estado. Esos colores se mantienen cuando la fila está elegida o tiene el mouse encima. *Se comprueba:* test que carga un turno de cada estado y revisa el color de cada fila; paso manual con lectura del color del texto en una fila normal, una elegida y una bajo el mouse.
- RF-19: EL SISTEMA cumple el contraste mínimo AA (4,5:1) en cada color de estado sobre la superficie, la fila elegida y la fila bajo el mouse. *Se comprueba:* test que calcula los 12 pares de la tabla "Pares de texto y fondo nuevos" y falla si alguno da menos de 4,5:1.
- RF-20: EL SISTEMA define los cuatro colores de estado en el mismo lugar que el resto de la paleta, y ninguna pantalla los escribe fijados. *Se comprueba:* el test de colores fijados de la spec 001 (RF-10 y RF-11 de la 001) sigue pasando.

### Filtros compactos
- RF-21: EL SISTEMA muestra los filtros de Turnos en una sola fila, con dos listas desplegables en las que no se puede escribir, rotuladas "Fecha:" y "Estado:":
  - Fecha: Hoy, Próximos, Todos. Al abrir la app está elegida "Hoy".
  - Estado: Todos, Programados, Atendidos, Cancelados, Inasistencia. Al abrir la app está elegida "Programados".

  CUANDO el usuario elige una opción, EL SISTEMA recarga la tabla con los mismos turnos que hoy muestra esa combinación de filtros. *Se comprueba:* test que elige cada opción y revisa qué filtro se pide; paso manual comparando con la versión anterior.
- RF-22: EL SISTEMA muestra en Pacientes, Médicos y Especialidades la búsqueda en la misma fila que los botones Crear y Refrescar, sin recuadro propio. En Médicos, la misma fila también tiene el filtro por especialidad y su botón Todas. La búsqueda, Limpiar, el filtro por especialidad y Refrescar se comportan igual que hoy. *Se comprueba:* abriendo cada sección; paso manual buscando y limpiando.
- RF-23: EL SISTEMA muestra completos, sin cortes, todos los controles de la fila de filtros o búsqueda, todos los botones de la barra de acciones y todas las columnas de cada tabla de sección, sin desplazar la tabla hacia los costados, en estos dos casos:
  - ventana restaurada y achicada a su tamaño mínimo, que la app ve de 1100×640;
  - ventana maximizada en la pantalla de referencia: la del equipo de desarrollo, de 1920×1080 con la escala de Windows al 150 %, en la que la app ve una pantalla de 1280×720.

  Por qué alcanza con la pantalla de referencia: 1280×720 es más chica que 1366×768 en ancho y en alto, y en los dos casos la app dibuja la letra del mismo tamaño. Lo que entra en la pantalla de referencia también entra con la ventana maximizada en 1366×768 al 100 %, así que ese caso no se comprueba aparte.

  *Se comprueba:* paso manual en las cuatro secciones, en el equipo de desarrollo y sin cambiar su resolución ni su escala, con una captura por sección en cada caso.

### Baja de especialidades
- RF-24: CUANDO el usuario confirma Dar de baja en Especialidades, EL SISTEMA marca la especialidad como inactiva, no la borra de la base y muestra el texto de éxito de la tabla "Textos". *Se comprueba:* test sin base de la regla de baja; paso manual que revisa en la base que el registro sigue existiendo.
- RF-25: SI la especialidad tiene médicos activos asignados, ENTONCES EL SISTEMA no la da de baja y muestra el aviso "Baja rechazada por médicos" de la tabla "Textos". Los médicos dados de baja no cuentan. *Se comprueba:* test sin base con un médico activo (rechaza) y con solo médicos dados de baja (da de baja).
- RF-26: EL SISTEMA no muestra las especialidades dadas de baja en la tabla de Especialidades ni en las listas donde se elige una especialidad: el filtro de Médicos, el alta de médico y Programar turno. La lista del filtro de Médicos se vuelve a cargar al mostrar la sección Médicos y con Refrescar; las de los diálogos, al abrirlos. SI la especialidad elegida en el filtro de Médicos ya no está en la lista al recargarla, ENTONCES EL SISTEMA vuelve el filtro a "Todas". *Se comprueba:* paso manual: dar de baja una especialidad con el filtro de Médicos puesto en ella, volver a Médicos y abrir los dos diálogos.
- RF-27: EL SISTEMA sigue mostrando el nombre de una especialidad dada de baja en los turnos que ya la tenían, en la tabla de Turnos, y esos turnos conservan sus acciones. Los reportes no cambian: siguen tomando las especialidades asignadas a cada médico. *Se comprueba:* paso manual con un turno de una especialidad dada de baja.
- RF-28: SI el usuario crea una especialidad con el ID o el nombre de una especialidad dada de baja, o le cambia el nombre a una por el de una dada de baja, ENTONCES EL SISTEMA no la guarda y muestra el aviso de la tabla "Textos" que corresponde (ID o nombre). El ID se sigue cargando a mano, como hoy. *Se comprueba:* test sin base de la regla de alta y de modificación.
- RF-29: CUANDO se actualiza una base que ya existe, EL SISTEMA deja activas todas las especialidades que había. *Se comprueba:* aplicando el cambio en la estructura de la base sobre una base con datos y contando las especialidades activas antes y después.
- RF-30: EL SISTEMA no tiene ningún camino que borre una especialidad de la base: ni desde la pantalla, ni desde las reglas, ni como efecto del borrado de otro registro. *Se comprueba:* búsqueda en el código de borrados sobre especialidades; revisión de la estructura de la base.

### Lo que no cambia
- RF-31: EL SISTEMA mantiene los mismos datos, columnas (salvo "Acciones"), filtros, confirmaciones de sí/no, mensajes y formatos de fecha y hora que tenía antes de esta spec, salvo lo que piden RF-1 a RF-30. También siguen cumpliéndose los requisitos de la spec 001, en especial los atajos Alt+1 a Alt+5 y que todo el contenido de cada sección entre en la pantalla sin cortes (RF-3 y RF-19 de la 001). Desde esta spec, RF-19 de la 001 se comprueba con la ventana maximizada en la pantalla de referencia de RF-23, en las cinco secciones, en lugar de 1366×768 al 100 %, que queda cubierta (RF-23). *Se comprueba:* los tests automáticos existentes siguen pasando, más un recorrido manual: programar, atender (con receta), cancelar y marcar inasistencia de un turno; alta, modificación y baja de paciente, médico y especialidad; ver historial.

## Requisitos no funcionales
- RNF-1: Lenguaje de la interfaz en español, como hoy.
- RNF-2: El estado del turno nunca se indica solo con color: la palabra del estado sigue escrita (RF-18).
- RNF-3: Las pantallas dejan de consultar y modificar especialidades directamente en la base (principio 2 de la constitución), solo para lo que usa esta spec: la tabla de Especialidades, la baja, el alta y la modificación (RF-28) y las listas donde se elige especialidad (RF-26). El resto de las consultas que hoy hacen las pantallas queda para la spec 004.

## Casos límite
- Tabla vacía (por ejemplo, ningún turno con el filtro elegido): no hay fila elegida y los botones quedan deshabilitados (RF-5).
- Turno Programado de hoy cuya hora ya pasó: sigue siendo un turno con acciones, igual que hoy.
- Turno Programado con fecha anterior a hoy: hoy pasa a Inasistencia al cargar la tabla, que es una regla del dominio. Si igual llegara a la tabla, no tiene acciones (RF-6).
- La app sigue abierta al pasar la medianoche: qué turnos tienen acciones se vuelve a calcular en la siguiente recarga de la tabla, igual que hoy.
- Turnos Programados de un paciente o un médico dados de baja: siguen en la tabla y conservan sus acciones, igual que hoy.
- Turno de una especialidad dada de baja: sus acciones siguen igual (RF-27).
- La tabla de Turnos muestra como máximo los 100 turnos más recientes de la combinación de filtros, igual que hoy. Esta spec no cambia ese límite.
- El foco está en un campo de búsqueda: Enter y Supr se comportan como en cualquier campo de texto (Supr borra el carácter) y no disparan acciones. RF-11 y RF-12 solo valen con el foco en la tabla.
- El usuario presiona Supr y responde "No" en la confirmación: no cambia nada, la fila sigue elegida y el foco vuelve a la tabla (RF-15).
- Una acción falla (por ejemplo, un error de base): se muestra el mismo mensaje de error que hoy; la tabla no pierde la fila elegida.
- Modificar un paciente con campos vacíos (por ejemplo, sin teléfono): el diálogo se abre con los mismos datos que hoy.
- Paciente sin historial: Historial muestra el mismo aviso que hoy ("No tiene historial médico registrado").
- Un estado de turno que no está en la tabla de colores: la fila se muestra con el color de texto normal de la paleta.
- Un diálogo abierto (Atender, Modificar, Historial): Enter y Supr de la tabla no actúan mientras el foco está en el diálogo.
- Pantalla de 1366×768 con la escala al 100 %: no se comprueba aparte; queda cubierta por la pantalla de referencia (RF-23).
- Tamaño mínimo con la escala al 150 %: la app ve la ventana de 1100×640, aunque en la pantalla ocupe más lugar. Es el mismo caso que 1100×640 al 100 %, así que se comprueba en el equipo de desarrollo sin cambiar la escala.
- El equipo de desarrollo cambia de pantalla o de escala: la referencia de RF-23 no cambia sola. Hay que actualizar esta spec con la pantalla nueva y revisar que siga siendo más chica que 1366×768 en ancho y en alto; si no lo es, vuelve el caso de 1366×768 al 100 %.

## Fuera de alcance
- Reactivar una especialidad dada de baja: no hay forma de hacerlo desde la app en esta versión.
- Que el ID de especialidad se asigne solo: se sigue cargando a mano.
- Avisos dentro de la app en lugar de los cuadros de sí/no e información, barra de estado, y diálogos que respondan a Enter y Esc: spec 003.
- Formato de fechas dd/mm/aaaa y horas HH:MM en las tablas: spec 003 (lo dejó así la spec 001).
- Diálogos que quedan debajo de la barra de tareas con la escala 150 %, y el botón "Eliminar" apretado en Agregar receta: spec 003 o 005.
- El resto de las consultas que hacen las pantallas directamente en la base: spec 004 (RNF-3).
- Rediseño de Programar turno y Atender turno, y los colores provisorios de horario libre u ocupado de Programar turno: spec 005. La spec 001 los dejaba "hasta la spec 002"; esa referencia pasa a decir spec 005 (ver criterios).
- Horario "7:00: - 7:30:" del listado de turnos por médico y colores del gráfico de asistencia: spec 006.
- Tablas de los diálogos y de los reportes: no tienen barra de acciones.
- Menú con clic derecho, doble clic para la acción principal y elegir varias filas a la vez.
- El borrado en cascada que todavía hay en otras tablas (deuda 4 de la arquitectura): esta spec solo cambia lo que afecta a especialidades (RF-30).
- El ID de paciente que se carga a mano: no es parte de las tablas.
- Comprobar en otras resoluciones o escalas, incluida la ventana maximizada en 1366×768 al 100 % (cubierta por RF-23).

## Criterios de finalización
- RF-1 a RF-31 y RNF-1 a RNF-3 se cumplen con su forma de comprobación.
- Los tests automáticos existentes siguen pasando, junto con los nuevos de barra de acciones, teclado, selección, reglas del turno, colores por estado, contraste y baja de especialidades.
- Se levantó la app en el equipo de desarrollo y se recorrieron las cuatro secciones en los dos casos de RF-23, con una captura de cada sección en cada caso.
- Documentación actualizada:
  - la descripción del dominio dice que las especialidades se dan de baja y no se borran, y que para darlas de baja no puede haber médicos activos asignados;
  - el principio 9 de la constitución suma las especialidades a la lista de datos que se dan de baja (cambio que el usuario aprueba al aprobar esta spec);
  - la spec 001 y la excepción del test de colores fijados dicen "spec 005" donde hoy dicen que los colores de horario libre u ocupado se mantienen hasta la spec 002.

## Decisiones tomadas en esta versión
- Respuestas del usuario (2026-12-04): barra de acciones sobre la fila elegida; Enter para la acción principal y Supr para la de baja; color de texto de la fila por estado; filtros con listas desplegables; baja lógica de especialidades dentro de esta spec; se mantienen los cuadros de sí/no.
- Decisiones del usuario tras la revisión (2026-12-04):
  - Cancelar turno y No asistió pasan por las reglas del turno (RF-9).
  - De las consultas de especialidades, solo sale de las pantallas lo que usa la baja, y no queda ningún camino que borre una especialidad (RNF-3, RF-30).
  - Para rechazar la baja solo cuentan los médicos activos (RF-25).
  - El ID de especialidad se sigue cargando a mano y el aviso dice si el ID o el nombre son de una especialidad dada de baja (RF-28).
  - Se comprueba también el caso de la escala 150 % (RF-23).
- Decisión del usuario (2026-12-04, después de aprobar la spec): la referencia de tamaño es la pantalla del equipo de desarrollo (1920×1080 al 150 %; la app ve 1280×720) y se saca la comprobación a 1366×768 al 100 %, para no tener que cambiar la resolución de la pantalla al verificar (RF-23).
- Valores de los cuatro colores de estado: los propuso el planificador y se aprueban con esta spec. Cancelado usa el mismo valor que Destructivo, porque cancelar es la acción destructiva de Turnos. Si se quiere un rojo distinto, se cambia en la tabla de colores.
- No asistió no tiene tecla: Supr queda para Cancelar turno, que es la acción de baja de Turnos.
- Decididos por el planificador al corregir la revisión (revisables al aprobar):
  - Los textos que no se nombran conservan los de hoy, con sus símbolos. Los botones nuevos de la barra no llevan símbolos. Los rótulos de búsqueda solo se acortan si no entran (tabla "Textos").
  - Toda recarga de la tabla sigue la misma regla de selección. Crear no elige la fila nueva, para no cambiar la fila con la que se venía trabajando.
  - Las teclas de movimiento de la tabla no cambian. Enter y Supr del teclado numérico valen igual que los del principal. El foco vuelve a la tabla al cerrar el diálogo o la confirmación.
  - Un botón deshabilitado usa los colores de deshabilitado de la spec 001, sin importar su rol (RF-3).
  - RF-27 queda solo para los turnos: los reportes toman las especialidades asignadas al médico y no el turno, así que esta spec no los cambia.
  - Los casos límite de medianoche, pacientes o médicos dados de baja, turnos de una especialidad dada de baja, límite de 100 turnos y campos vacíos quedan como hoy.

## Dudas abiertas
Ninguna.

## Cambios
- 2026-12-04 — Escala de pantalla (ADR-003), aprobado por el usuario. Las medidas de RF-23 (1100×640 y la pantalla de referencia que la app ve de 1280×720) son con la escala al 100 %. Desde este cambio la app dibuja en píxeles reales: al 150 %, la ventana mínima mide 1650×960 y la pantalla de referencia, 1920×1080. Lo que pide RF-23 no cambia.
- 2026-12-04 — Implementada (T1 a T10). Validada RF por RF por el revisor (328/328 tests, ningún RF sin cubrir) y probada a mano por el usuario contra `turnero-mysql`.
- 2026-12-04 — Referencia de tamaño (RF-23 y RF-31), aprobada por el usuario (incluido el agregado del caso de tamaño mínimo al 150 %).
  - Antes: RF-23 se comprobaba en tres casos: 1100×640 al 100 %, maximizada en 1366×768 al 100 % y maximizada en el equipo de desarrollo al 150 %. RF-31 pedía que todo entrara a 1366×768.
  - Ahora: dos casos, los dos en el equipo de desarrollo sin cambiar su resolución ni su escala: la ventana achicada a su tamaño mínimo (la app la ve de 1100×640) y maximizada en la pantalla de referencia (1920×1080 al 150 %; la app ve 1280×720). 1366×768 al 100 % no se comprueba aparte: queda cubierta porque es más grande en ancho y en alto, con la letra del mismo tamaño. RF-31 comprueba RF-19 de la 001 en la pantalla de referencia.
  - Se sumaron tres casos límite, un punto en "Fuera de alcance" y la decisión del usuario; el criterio de finalización pasa a dos casos.
  - Motivo: decisión del usuario, para no volver a cambiar la resolución de su pantalla al verificar.
  - Agregado del planificador (revisable): el caso de 1100×640 deja de pedir la escala al 100 %, porque con la escala al 150 % la app ve la ventana del mismo tamaño y así tampoco hay que cambiar la escala.
- 2026-12-04 — Aprobada por el usuario, con los tres cambios de documentación de los criterios de finalización (dominio, principio 9 de la constitución con las especialidades y la referencia de los colores de horario a la spec 005).
- 2026-12-04 — Correcciones de la revisión de QA, antes de aprobar.
  - RF-9 nuevo: Cancelar turno y No asistió por las reglas del turno, con aviso de error si la transición no es válida (decisión D1 del usuario).
  - RF-3: suma los colores del botón deshabilitado. Antes chocaba con RF-5 y RF-6, que deshabilitan botones con color destructivo o principal.
  - Teclado: RF-10 (teclas de movimiento), Enter y Supr del teclado numérico (RF-11, RF-12) y RF-15 (el foco vuelve a la tabla), nuevos o ampliados.
  - Selección: "misma fila" definida por identificador y "recarga de la tabla" definida con todos sus casos. RF-16 suma que la fila queda a la vista y qué pasa al crear; RF-17, dónde queda el foco.
  - RF-23 (antes RF-21): suma el caso de la escala 150 % (D5) y la ventana maximizada en 1366×768.
  - Baja de especialidades:
    - RF-25: solo cuentan los médicos activos (D3).
    - RF-26: cuándo se recargan las listas y qué pasa con el filtro de Médicos.
    - RF-27: se limita a los turnos. Antes decía que los reportes seguían mostrando la especialidad, pero toman las especialidades del médico.
    - RF-28: suma el ID (D4).
    - RF-30 nuevo: ningún camino borra una especialidad (D2).
    - RNF-3 nuevo: las pantallas dejan de consultar especialidades directamente (D2).
  - Tabla "Textos" nueva, con rótulos y mensajes exactos.
  - Casos límite nuevos: medianoche, pacientes o médicos dados de baja, turnos de una especialidad dada de baja, límite de 100 turnos, campos vacíos, foco tras "No".
  - Fuera de alcance y criterios: los colores de horario de Programar turno pasan explícitamente a la spec 005, y se pide actualizar la referencia de la spec 001 y del test. Se suma la actualización del dominio y del principio 9 de la constitución.
  - Se renumeraron los requisitos: RF-9 a RF-31.
  - Se reemplazaron "caso de uso" y "esquema" por palabras simples, porque no figuran en el glosario.

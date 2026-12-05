# Spec 001 — Base visual
Estado: implementada

## Contexto y objetivo
El usuario pidió que la interfaz se vea "más moderna, como un sanatorio moderno". El rediseño se divide en varias specs. Esta es la primera y arma la base sobre la que se apoyan las demás: navegación, encabezado, una paleta y una tipografía únicas, y el tamaño de la ventana.

Por qué hace falta (verificado en el código):
- La ventana principal usa pestañas, abre con un tamaño fijo y no tiene ningún atajo de teclado.
- Los textos usan tipografías y tamaños fijados uno por uno en cada pantalla: hay 106 apariciones de la tipografía Arial en 16 archivos de la interfaz.
- Hay colores sueltos de estilos distintos. La ventana del reporte de pacientes atendidos usa su propia paleta (azules, verdes y grises) y el diálogo de rango de fechas tiene un botón verde con texto blanco. Varios de esos pares no llegan al contraste mínimo AA: por ejemplo, el verde del botón Generar con texto blanco da cerca de 2,8:1.
- En Turnos, la tabla no se dibuja dentro de su recuadro "Turnos": el recuadro solo contiene la barra de desplazamiento y la tabla queda afuera.
- Reportes tiene un título propio dentro de la sección, aparte del nombre de la pestaña.

Objetivo: que la app tenga una apariencia única y serena, se navegue con barra lateral y teclado y siga haciendo exactamente lo mismo que hoy.

## Usuarios
Personal administrativo de la clínica, que usa la app muchas horas por día. No hay login ni roles.

## Historias de usuario
- HU-1. Como administrativo, quiero ver siempre en qué sección estoy y saltar a otra con un clic o con el teclado, para moverme rápido durante todo el día.
- HU-2. Como administrativo, quiero colores y letras uniformes y con buen contraste, para leer sin cansarme durante muchas horas.
- HU-3. Como administrativo, quiero que todo el contenido de cada sección entre en mi pantalla, para no perder botones ni datos.

## Definiciones
- **Sección:** cada una de las cinco pantallas principales que hoy son pestañas: Turnos, Pacientes, Médicos, Especialidades y Reportes.
- **Ventana de la app:** la ventana principal, sus secciones y los diálogos que dibuja la app (por ejemplo: Programar turno, Atender turno, altas y modificaciones, historial, rango de fechas y ventanas de resultado de los reportes). No son ventanas de la app los avisos nativos del sistema (mensajes de confirmación, error e información), el selector de archivos, el calendario desplegable del selector de fecha ni la ventana donde se abre el gráfico de asistencia.
- **Foco (de teclado):** el elemento de la ventana que recibe lo que se escribe o las teclas que se presionan. (Término nuevo para el glosario.)
- **Contraste mínimo AA:** relación de contraste entre el color del texto y el de su fondo de al menos 4,5:1 para texto normal, calculada con la fórmula de las pautas de accesibilidad WCAG 2.1. (Término nuevo para el glosario.)
- **Color fijado:** un color escrito directamente en el código de las pantallas, ya sea como código (#RGB o #RRGGBB) o como nombre de color ("white", "red", "gray", "green", "darkblue", etc.).
- **Paleta "Clínica serena":** los colores de la app. Los valores van en la spec, y no solo el criterio de contraste, porque son la identidad que eligió el usuario y permiten comprobar el contraste par por par.

| Uso | Color |
| --- | --- |
| Fondo de la barra lateral | #0B3B4F |
| Texto de las secciones inactivas en la barra lateral | #B8C7D1 |
| Fondo de la sección activa en la barra lateral | #0F6E78 |
| Texto de la sección activa en la barra lateral | #FFFFFF |
| Principal (botones principales) | #0F6E78, con texto #FFFFFF |
| Fondo de la ventana | #F5F7F8 |
| Superficie (tablas, recuadros, diálogos) | #FFFFFF |
| Fondo del encabezado | #FFFFFF |
| Fondo de los campos de texto | #FFFFFF |
| Texto | #1F2933 |
| Texto secundario | #52606D |
| Texto deshabilitado | #66717E |
| Fila seleccionada en tablas | #D7ECEE |
| Fila bajo el mouse en tablas | #EEF3F5 |
| Indicador de foco | #0F6E78 en campos de texto, tablas y demás elementos sin relleno de color; #FFFFFF sobre el relleno en los botones principal, destructivo y de la barra lateral (borde, no texto) |
| Bordes | #D9E2E7 (no se usa para texto) |
| Destructivo | #B42318, con texto #FFFFFF |

El color destructivo es solo para acciones que destruyen o cancelan datos (por ejemplo, cancelar un turno). No se usa para el botón que solo cierra un diálogo sin cambiar nada.

**Pares de texto y fondo que se usan** (contraste calculado con la fórmula WCAG 2.1, redondeado; el test de RF-12 lo recalcula exacto):

| Texto | Fondo | Contraste |
| --- | --- | --- |
| #FFFFFF | #0B3B4F (barra lateral) | ≈ 12,0:1 |
| #B8C7D1 | #0B3B4F (barra lateral) | ≈ 6,9:1 |
| #FFFFFF | #0F6E78 (sección activa, botón principal) | ≈ 6,0:1 |
| #FFFFFF | #B42318 (destructivo) | ≈ 6,6:1 |
| #1F2933 | #FFFFFF (superficie, encabezado, campos) | ≈ 14,8:1 |
| #1F2933 | #F5F7F8 (fondo) | ≈ 13,7:1 |
| #1F2933 | #D7ECEE (fila seleccionada) | ≈ 12,0:1 |
| #1F2933 | #EEF3F5 (fila bajo el mouse) | ≈ 13,2:1 |
| #52606D | #FFFFFF | ≈ 6,5:1 |
| #52606D | #F5F7F8 | ≈ 6,0:1 |
| #66717E | #FFFFFF | ≈ 5,0:1 |
| #66717E | #F5F7F8 | ≈ 4,6:1 |

**Pares del indicador de foco** (no es texto: mínimo 3:1; el test de RF-13 lo recalcula exacto):

| Indicador | Se dibuja sobre | Contraste |
| --- | --- | --- |
| #0F6E78 | #FFFFFF (superficie, campos) | ≈ 5,96:1 |
| #0F6E78 | #F5F7F8 (fondo) | ≈ 5,55:1 |
| #FFFFFF | #0F6E78 (botón principal) | ≈ 5,96:1 |
| #FFFFFF | #B42318 (botón destructivo) | ≈ 6,57:1 |
| #FFFFFF | #0B3B4F (botón inactivo de la barra lateral) | ≈ 12,0:1 |

- **Tipografía única:** Segoe UI, en todos los textos de las ventanas de la app.
- **Tamaños de texto** (lista cerrada):

| Uso | Tamaño |
| --- | --- |
| Texto normal (tablas, campos, botones) | 10 pt |
| Etiqueta de campo | 10 pt seminegrita |
| Texto de la barra lateral | 11 pt |
| Título de recuadro | 12 pt seminegrita |
| Título del encabezado (nombre de la sección) | 18 pt seminegrita |

## Requisitos funcionales

### Navegación
- RF-1: EL SISTEMA muestra una barra lateral fija a la izquierda con las secciones, en este orden: Turnos, Pacientes, Médicos, Especialidades y Reportes. *Se comprueba:* abriendo la app.
- RF-2: CUANDO el usuario hace clic en una sección de la barra lateral, EL SISTEMA muestra esa sección y la marca como activa, con fondo #0F6E78 y texto #FFFFFF. Las demás quedan sobre el fondo de la barra lateral con texto #B8C7D1. *Se comprueba:* clic en cada sección.
- RF-3: MIENTRAS la ventana principal tiene el foco, CUANDO el usuario presiona Alt+1, Alt+2, Alt+3, Alt+4 o Alt+5, EL SISTEMA muestra la sección número 1 a 5 de la barra lateral (en el orden de RF-1) y la marca como activa igual que con un clic. *Se comprueba:* test que simula cada atajo y revisa la sección activa; paso manual con el foco dentro de una tabla y dentro de un campo de búsqueda.
- RF-4: SI el foco está en un campo de texto cuando el usuario presiona uno de los atajos de RF-3, ENTONCES EL SISTEMA solo cambia de sección y no escribe ningún carácter en el campo. *Se comprueba:* test que pone el foco en un campo de búsqueda, simula Alt+2 y revisa que el texto del campo no cambió; paso manual.
- RF-5: CUANDO se abre la app, EL SISTEMA muestra la sección Turnos como activa. *Se comprueba:* abriendo la app.
- RF-6: CUANDO el usuario vuelve a una sección que ya había visitado, EL SISTEMA la muestra con los mismos filtros, búsquedas y datos que tenía al dejarla, igual que hoy con las pestañas. *Se comprueba:* paso manual: elegir un filtro en Turnos, ir a Pacientes y volver.

### Encabezado
- RF-7: EL SISTEMA muestra arriba del contenido un encabezado con el nombre de la sección activa y la fecha de hoy en formato dd/mm/aaaa. *Se comprueba:* test que cambia de sección y revisa el texto; paso manual comparando con la fecha del equipo.
- RF-8: EL SISTEMA no muestra dentro de las secciones un título propio que repita el nombre de la sección; el encabezado lo reemplaza (por ejemplo, el título "Reportes" de esa sección). *Se comprueba:* recorriendo las cinco secciones.
- RF-9: CUANDO cambia la sección activa, EL SISTEMA actualiza el nombre del encabezado y vuelve a tomar la fecha de hoy. *Se comprueba:* test con una fecha simulada que cambia entre dos cambios de sección.

### Apariencia
- RF-10: EL SISTEMA usa solo colores de la paleta "Clínica serena" en todas las ventanas de la app. Única excepción hasta la spec 005: los colores que ya indican si un horario está libre u ocupado en Programar turno. *Se comprueba:* test que recorre todo el código de las pantallas y diálogos y falla si encuentra un color fijado fuera de la paleta (salvo esa excepción); revisión manual de cada ventana de la app. El test no recorre el código que genera los gráficos de reportes.
- RF-11: EL SISTEMA define la paleta, la tipografía y los tamaños de texto en un solo lugar: cambiar un valor ahí lo cambia en todas las ventanas de la app. *Se comprueba:* test que falla si aparece un color fijado o una tipografía fijada fuera de ese lugar (con la excepción de RF-10); paso manual cambiando un color.
- RF-12: EL SISTEMA cumple el contraste mínimo AA en todos los pares de texto y fondo de la tabla de pares de la paleta. *Se comprueba:* test que calcula el contraste de cada par y falla si alguno da menos de 4,5:1.
- RF-13: EL SISTEMA muestra un indicador de foco en el elemento que tiene el foco. En campos de texto, tablas y demás elementos sin relleno de color, el indicador es #0F6E78. En los botones rellenos (principal, destructivo y los de la barra lateral), es #FFFFFF dibujado sobre el relleno. En todos los casos contrasta al menos 3:1 con el color sobre el que se dibuja (tabla "Pares del indicador de foco"). *Se comprueba:* test que calcula el contraste de cada par del indicador y falla si alguno da menos de 3:1; paso manual recorriendo una sección y un diálogo con Tab, comprobando que el indicador se ve en un campo, en una tabla y en un botón principal (y en un botón destructivo si alguna ventana de la app lo usa).
- RF-14: EL SISTEMA muestra todos los textos de las ventanas de la app con la tipografía única y solo con los tamaños de la lista cerrada. *Se comprueba:* el test de RF-11 y revisión manual.
- RF-15: EL SISTEMA reemplaza los colores propios de la ventana del reporte de pacientes atendidos y del diálogo de rango de fechas, incluido el botón verde, por colores de la paleta. *Se comprueba:* abrir ambos diálogos y revisar; queda cubierto por los tests de RF-10 y RF-12.
- RF-16: EL SISTEMA muestra la tabla de Turnos dentro de su recuadro "Turnos", con su barra de desplazamiento al lado. *Se comprueba:* abriendo la sección Turnos.

### Ventana
- RF-17: CUANDO se abre la app, EL SISTEMA muestra la ventana maximizada, con el título "Turnero Médico – Hospital DAO". *Se comprueba:* abriendo la app.
- RF-18: CUANDO el usuario restaura la ventana (deja de estar maximizada), EL SISTEMA no permite achicarla por debajo de 1100×640. Si la pantalla es menor que 1100×640, el mínimo es el tamaño de la pantalla. *Se comprueba:* paso manual: restaurar la ventana e intentar achicarla.
- RF-19: MIENTRAS la ventana está maximizada en una pantalla de 1366×768 con la escala de Windows al 100 %, EL SISTEMA muestra todo el contenido de cada sección sin partes cortadas y sin barras de desplazamiento, salvo las de las tablas. *Se comprueba:* paso manual en cada sección con esa resolución y escala.

### Lo que no cambia
- RF-20: EL SISTEMA mantiene en cada sección y diálogo los mismos datos, filtros, acciones y formatos de fecha y hora que tenía antes de esta spec. *Se comprueba:* los tests automáticos existentes siguen pasando, más un recorrido manual: programar, atender (con receta), cancelar y marcar inasistencia de un turno; alta y modificación de paciente, médico y especialidad; ver historial; generar los cuatro reportes.

## Requisitos no funcionales
- RNF-1: Lenguaje de la interfaz en español, como hoy.
- RNF-2: Cambiar de sección no vuelve a construir la sección: solo la muestra (así se cumple RF-6).

## Casos límite
- Un diálogo tiene el foco: Alt+1 a Alt+5 no cambian de sección. Si el usuario vuelve a hacer clic en la ventana principal con un diálogo abierto, los atajos funcionan como hoy funcionan los clics. Que los diálogos bloqueen la ventana principal llega en la spec 003.
- Se presiona el atajo de la sección que ya está activa: no pasa nada visible (no se recarga ni pierde filtros).
- La app sigue abierta al pasar la medianoche: la fecha del encabezado cambia, a más tardar, en el siguiente cambio de sección (RF-9).
- El equipo no tiene la tipografía Segoe UI: la app abre igual, con la tipografía predeterminada del sistema.
- Pantalla menor a 1100×640: la ventana abre maximizada y, al restaurarla, su mínimo es el tamaño de la pantalla (RF-18).

## Fuera de alcance
- Sección o pantalla de Inicio con la agenda del día: llega en la spec 006. Esta spec no la incluye en la barra lateral. Cuando llegue, la 006 define su lugar y cómo cambian los atajos.
- Formato de fechas (dd/mm/aaaa) y horas (HH:MM) en tablas, resúmenes y campos donde se escribe: pasa a la spec 003. Hoy hay código que lee la fecha del texto de la fila (para decidir si un turno ya pasó, y para copiarla al formulario de Modificar paciente y Modificar médico) y espera el formato aaaa-mm-dd. Cambiar solo lo que se muestra rompería esas acciones.
- Barra de estado inferior (conexión a la base y avisos de las acciones): pasa a la spec 003. Comprobar la conexión necesita un caso de uso nuevo y compartiría la conexión única con el proceso de recordatorios.
- Tablas con acciones visibles y accesibles por teclado, colores por estado del turno y filtros compactos (spec 002). Los colores de horario libre u ocupado de Programar turno se mantienen hasta la spec 005, y los del gráfico de asistencia hasta la spec 006.
- Diálogos que respondan a Enter y Esc y que bloqueen la ventana principal, validación dentro del formulario y avisos sin ventanas emergentes (spec 003).
- Sacar el SQL directo de las pantallas hacia los casos de uso (spec 004).
- Rediseño de Programar turno y Atender turno (spec 005). En esta spec solo cambian sus colores (con la excepción de RF-10) y su tipografía.
- Reportes dentro de la app (spec 006). El gráfico de asistencia se sigue abriendo como hoy.
- La baja de Especialidades hoy borra el registro de la base, lo que choca con el principio 9 de la constitución. Esta spec no lo corrige: RF-20 mantiene el comportamiento actual.
- Que la app abra sin base de datos: hoy las pantallas consultan la base al construirse.
- Cambiar el título de la ventana (decisión del usuario).
- Login, roles y modo oscuro.

## Criterios de finalización
- RF-1 a RF-20, RNF-1 y RNF-2 se cumplen con su forma de comprobación.
- Los tests automáticos existentes siguen pasando, junto con los nuevos de contraste, colores fijados, tipografía, encabezado y atajos.
- Se levantó la app y se revisaron las cinco secciones y todas las ventanas de la app, maximizada a 1366×768 con escala al 100 %, con una captura de cada sección.
- `docs/glosario.md` incluye "Contraste mínimo AA (WCAG 2.1)" y "Foco (de teclado)", con el lugar donde se aplican.

## Decisiones tomadas en esta versión
- La fecha del encabezado (dd/mm/aaaa) queda en la 001: es un texto nuevo que ningún código vuelve a leer, así que no afecta lo que se movió a la 003.
- Completé la paleta con fondo de sección activa (#0F6E78), fila seleccionada (#D7ECEE), fila bajo el mouse (#EEF3F5), indicador de foco (#0F6E78), texto deshabilitado (#66717E) y fondos de encabezado y campos (#FFFFFF), todos derivados de los colores aprobados.
- El texto deshabilitado también cumple 4,5:1, aunque las pautas lo eximen, para que todos los pares de la tabla sigan la misma regla.
- El indicador de foco no es texto: se exige 3:1 contra el color sobre el que se dibuja, que es lo que piden las pautas para bordes e indicadores (ver "Cambios").
- La carpeta concreta que recorre el test de colores va en el plan. La spec dice "el código de las pantallas y diálogos, no el de los gráficos de reportes".
- Las ventanas que no dibuja la app (avisos nativos, selector de archivos, calendario desplegable, gráfico) quedan fuera de la paleta porque su aspecto lo pone el sistema o la herramienta de gráficos.
- Conflicto entre maximizada y tamaño mínimo: la app abre maximizada, el mínimo se aplica al restaurar y en pantallas chicas el mínimo es la pantalla.

## Dudas abiertas
Ninguna.

## Cambios
- 2026-12-04 — Escala de pantalla (ADR-003), aprobado por el usuario.
  - Antes: la app dejaba que Windows agrandara la ventana entera con la escala mayor a 100 % (`high_dpi=False`) y se veía borrosa. 1100×640 (RF-18) era una medida en píxeles de la app.
  - Ahora: la app dibuja en la resolución real de la pantalla y se ve nítida. 1100×640 es la medida con la escala al 100 %; al 150 % son 1650×960 píxeles reales, el mismo tamaño en pantalla. Lo que pide cada requisito no cambia.
- 2026-12-03 — RF-13 (indicador de foco), aprobado por el usuario.
  - Antes: el indicador era siempre #0F6E78, con 3:1 contra el fondo de la ventana y la superficie.
  - Ahora: es #0F6E78 en campos, tablas y elementos sin relleno, y #FFFFFF sobre el relleno en los botones principal y destructivo. El contraste se mide contra el color sobre el que se dibuja.
  - Se sumó la tabla "Pares del indicador de foco" y se amplió la comprobación manual.
  - Motivo: en la prueba técnica (T1), un indicador #0F6E78 sobre el botón principal #0F6E78 no se ve.
  - Agregado del planificador, para que la regla general de 3:1 se cumpla: los botones de la barra lateral también son rellenos y llevan el indicador blanco. Con #0F6E78 sobre #0B3B4F el contraste sería de cerca de 2:1. Se sumó el par #FFFFFF sobre #0B3B4F.
- 2026-12-03 — Tabla de pares de texto y fondo: dos valores estaban truncados en lugar de redondeados (#1F2933/#FFFFFF da 14,76 → 14,8; #52606D/#FFFFFF da 6,46 → 6,5). No cambia ningún requisito: todos los pares siguen superando 4,5:1. Lo encontró el test de T3.
- 2026-12-04 — Referencia de tamaño desde la spec 002 (decisión del usuario). Los requisitos de esta spec no cambian.
  - RF-19 se verificó maximizada a 1366×768 con la escala al 100 %, antes de este cambio.
  - Desde la spec 002, la referencia de tamaño es la pantalla del equipo de desarrollo: 1920×1080 con la escala al 150 %, en la que la app ve 1280×720. Como es más chica que 1366×768 en ancho y en alto, y la letra se dibuja del mismo tamaño, cubre ese caso: RF-19 se sigue cumpliendo si el contenido entra en la pantalla de referencia (RF-23 y RF-31 de la 002).
- 2026-12-04 — Plazo de la excepción de colores de horario (RF-10), según la spec 002, aprobada por el usuario. Los requisitos de esta spec no cambian.
  - Antes: los colores de horario libre u ocupado de Programar turno se mantenían "hasta la spec 002".
  - Ahora: se mantienen hasta la spec 005 (rediseño de Programar y Atender turno); los del gráfico de asistencia, hasta la 006. La 002 no los cambió (sus "Fuera de alcance").

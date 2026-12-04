# Plan 002 — Tablas y acciones
Spec: `specs/002-tablas-acciones/spec.md` (aprobada el 2026-12-04). Cubre RF-1 a RF-31 y RNF-1 a RNF-3.

## Resumen
Cinco piezas:
1. **Barra de acciones y teclado.** Una pieza de pantalla compartida por las cuatro tablas de sección. Arma los botones, los habilita según la fila elegida, atiende Enter y Supr, conserva la fila elegida al recargar y devuelve el foco a la tabla (RF-1 a RF-8, RF-10 a RF-17).
2. **Cancelar turno y No asistió por las reglas del turno.** `GestorTurno` arma un `Turno` y usa sus transiciones. El DAO guarda el estado nuevo y el cambio en `cambio_estado` en un solo paso (RF-9).
3. **Colores por estado.** Cuatro colores nuevos en `paleta.py` y un estilo de tabla para Turnos que conserva el color del texto en la fila elegida (RF-18 a RF-20).
4. **Filtros compactos.** Listas desplegables en Turnos. En las otras tres secciones, la búsqueda pasa a la fila de Crear y Refrescar (RF-21 a RF-23).
5. **Baja lógica de especialidades.** Columna `activo` nueva con su migración. Las reglas pasan a `GestorEspecialidad` y desaparece todo `DELETE` sobre especialidades. Las listas muestran solo las activas (RF-24 a RF-30, RNF-3).

Lo que no cambia (RF-31): datos, columnas (salvo "Acciones"), confirmaciones, mensajes y formatos de fecha. La inasistencia automática (`TurnoDAO.marcar_inasistencias_vencidas`, deuda 3) sigue igual. Atender sigue usando su diálogo actual, que cambia el estado con su propio SQL (deuda 2, spec 005).

## Para aprobar junto con el plan (AGENTS.md: "Preguntá antes")

**Cambio en la estructura de la base (ya pedido por la spec)**
- `data/sql/create.sql`: la tabla `especialidad` suma `activo TINYINT(1) DEFAULT '1'` y `KEY idx_activo (activo)`, igual que `medico` y `paciente`.
- Migración nueva `data/sql/migrations/001_especialidad_activo.sql`. Es la primera: hoy la carpeta solo tiene `.gitkeep`.
  ```sql
  SET NAMES utf8mb4;
  USE hospital_db;
  -- Baja lógica de especialidades (spec 002). Las filas que ya existen
  -- quedan con activo = 1 por el valor por defecto (RF-29). Se corre una vez.
  ALTER TABLE especialidad
    ADD COLUMN activo TINYINT(1) DEFAULT '1' AFTER descripcion,
    ADD KEY idx_activo (activo);
  ```
- `data/sql/inserts.sql` no cambia: el `INSERT INTO especialidad` nombra sus columnas (`inserts.sql:14`), así que la columna nueva toma su valor por defecto.
- **Importante:** con el código nuevo, toda consulta de especialidades pide `activo`. Una base sin la migración deja las listas vacías y falla al dar de baja. Hay que correr la migración primero en `turnero-mysql` (puerto 3307) para verificar y, con el permiso del usuario, también en `hospital_db`. El `ALTER` solo agrega una columna y no borra datos.

**Archivos nuevos**
| Archivo | Para qué | RF |
| --- | --- | --- |
| `frontend/widgets/tabla_acciones.py` | Clase `TablaConAcciones`: barra de acciones, habilitación, Enter/Supr, recarga con la misma fila elegida, foco. | RF-1, RF-3, RF-5 a RF-8, RF-10 a RF-17 |
| `data/sql/migrations/001_especialidad_activo.sql` | Agrega `activo` a `especialidad` en bases que ya existen. | RF-29 |
| `tests/test_tabla_acciones.py` | La clase anterior, con filas y acciones falsas (sin base). | RF-3, RF-5 a RF-8, RF-10 a RF-17 |
| `tests/test_vistas_secciones.py` | Las cuatro vistas reales con controladores falsos: botones, columnas, reglas de Turnos, teclas, filtros, colores. | RF-1, RF-2, RF-4, RF-6, RF-9, RF-11, RF-12, RF-18, RF-21, RF-22, RF-26 |
| `tests/test_gestor_especialidad.py` | Reglas de alta, modificación y baja con el DAO falso (`MagicMock`). | RF-24, RF-25, RF-28 |
| `tests/test_sin_borrado_especialidad.py` | Lee el código y el SQL como texto. Ningún `DELETE` sobre especialidades; ninguna consulta a `Especialidad` como tabla principal en `frontend/`; `activo` en `create.sql` y en la migración. | RF-29 (parte), RF-30, RNF-3 |
| `docs/historial/AAAA-MM-DD-tablas-acciones.md` | Detalle del cierre, como en la spec 001. | — |

**Código que se borra** (lo exige la spec; no queda ningún uso)
- `EspecialidadDAO.eliminar`, `GestorEspecialidad.eliminar_especialidad` y `EspecialidadesController.eliminar`, los tres con `DELETE` o que lo llaman (RF-30).
- `TurnoController.cambiar_estado_turno` y `TurnoDAO.cambiar_estado`: cambian el estado sin pasar por `Turno` (RF-9). Hoy solo los usan `turnos_view.py:217,236` y `gestor_turno.py:88,106`, que cambian en este plan.
- El método `_on_tree_click` y la columna "Acciones" de las cuatro vistas (RF-2).

## Archivos que se modifican, por capa

### `entities/`
| Archivo | Cambio | RF |
| --- | --- | --- |
| `entities/turno.py` | Función nueva `turno_con_acciones(estado, fecha, hoy) -> bool`. `cancelar`, `marcar_inasistencia` y `_registrar_cambio` reciben `ahora: datetime \| None = None` y se lo pasan a `CambioEstado` (hoy usa `datetime.now()` adentro, `cambio_estado.py:19`). Sin `ahora` se comportan como hoy. | RF-6, RF-9 |

`entities/especialidad.py` no cambia: la baja se decide en `control/` con los datos del DAO.

### `control/`
| Archivo | Cambio | RF |
| --- | --- | --- |
| `control/gestor_turno.py` | `cancelar_turno(id_turno, ahora)` y `registrar_inasistencia(id_turno, ahora)` arman un `Turno` con el registro leído y usan sus transiciones. Guardan el cambio con `TurnoDAO.cambiar_estado_con_registro`. La conversión de la hora que hoy está dentro de `obtener_turnos_libres` (`:133-136`) pasa a una función `_a_hora(valor)` que usan los dos. | RF-9 |
| `control/gestor_especialidad.py` | `crear_especialidad(id, nombre, descripcion)` (hoy no recibe el ID, `:16`), `modificar_especialidad`, `dar_de_baja(id)` y `listar_activas()`. Se va `eliminar_especialidad`. | RF-24, RF-25, RF-28, RF-30, RNF-3 |
| `control/gestor_medico.py` | `listar_especialidades_activas()` delega en `EspecialidadDAO.listar_activas`. El gestor ya recibe ese DAO (`:20-23`). | RF-26 |

### `boundary/persistence/`
| Archivo | Cambio | RF |
| --- | --- | --- |
| `database.py` | `ejecutar_en_transaccion(pasos)`: corre varios cambios y los guarda todos juntos. Si un paso no cambia ninguna fila, deshace todo y devuelve `False`; si hay un error de MySQL, deshace todo y devuelve `None`. Hoy `ejecutar_consulta` confirma cada consulta por separado (`:112`). | RF-9 |
| `turno_dao.py` | `cambiar_estado_con_registro(id_turno, estado_anterior, estado_nuevo, fecha_hora)` reemplaza a `cambiar_estado`. `listar_especialidades` (`:150-155`) suma `descripcion` y `WHERE activo = 1`; la usa Programar turno. | RF-9, RF-26 |
| `especialidad_dao.py` | `listar_activas` (reemplaza a `listar_todas`, que solo usa el gestor), `buscar_por_id` devuelve también `activo`, `buscar_por_nombre`, `insertar(id, nombre, descripcion)` con el ID cargado a mano, `contar_medicos_activos(id)` y `dar_de_baja(id)`. Se va `eliminar`. | RF-24 a RF-26, RF-28, RF-30 |

SQL nuevo (todo en los DAOs):
```sql
-- turno_dao.cambiar_estado_con_registro: dos pasos en una sola transacción
UPDATE Turno SET estado = %s WHERE id_turno = %s AND estado = %s
INSERT INTO cambio_estado (id_turno, estado_anterior, estado_nuevo, fecha_cambio) VALUES (%s, %s, %s, %s)
-- especialidad_dao
SELECT id_especialidad, nombre, descripcion FROM Especialidad WHERE activo = 1 ORDER BY nombre
SELECT id_especialidad, nombre, descripcion, activo FROM Especialidad WHERE id_especialidad = %s
SELECT id_especialidad, nombre, activo FROM Especialidad WHERE nombre = %s
INSERT INTO Especialidad (id_especialidad, nombre, descripcion, activo) VALUES (%s, %s, %s, 1)
SELECT COUNT(*) AS total FROM Medico_Especialidad me JOIN Medico m ON m.matricula = me.matricula
       WHERE me.id_especialidad = %s AND m.activo = 1
UPDATE Especialidad SET activo = 0 WHERE id_especialidad = %s AND activo = 1
```
La comparación por nombre se hace en la base, con la misma regla de mayúsculas y acentos que la clave única `UNIQUE KEY (nombre)` (`create.sql:27`). Las tablas `cambio_estado`, `medico` y `medico_especialidad` ya existen, así que `tests/test_esquema.py` sigue pasando.

### `boundary/services/`
Sin cambios.

### `frontend/`
| Archivo | Cambio | RF |
| --- | --- | --- |
| `widgets/tabla_acciones.py` (nuevo) | Ver diseño 1. | RF-1, RF-3, RF-5 a RF-8, RF-10 a RF-17 |
| `styles/paleta.py` | Cuatro colores de estado en `PALETA`, `COLORES_ESTADO_TURNO` (estado → color) y `PARES_ESTADO_TURNO` (los 12 pares). El comentario de `COLORES_HORARIO_PROVISORIOS` (`:65`) pasa de "hasta la spec 002" a "hasta la spec 005". | RF-18 a RF-20 |
| `styles/theme.py` | Estilo `Estados.Treeview` y función `activar_colores_por_estado(tabla)` (diseño 3). | RF-18 |
| `views/turnos_view.py` | Sin columna Acciones ni `_on_tree_click`. Barra Atender / Cancelar turno / No asistió. Dos listas de solo lectura "Fecha:" y "Estado:" en la fila de Programar y Refrescar. Color por estado. Recibe `hoy=date.today` para los tests. | RF-1, RF-2, RF-4, RF-6, RF-9, RF-18, RF-21 |
| `views/pacientes_view.py` | Sin columna Acciones. Barra Modificar / Historial / Dar de baja. Búsqueda en la fila de Crear y Refrescar. | RF-1, RF-2, RF-4, RF-7, RF-22 |
| `views/medicos_view.py` | Igual que Pacientes, con el filtro por especialidad y "↻ Todas" en la misma fila. `_cargar_especialidades` pide la lista a `MedicosController` (sin SQL). Suma `al_mostrar()`, que recarga la lista. El contador queda a la derecha de la barra de acciones. | RF-1, RF-2, RF-22, RF-26 |
| `views/especialidades_view.py` | Sin columna Acciones. Barra Modificar / Dar de baja, con la confirmación y los textos de baja de la spec. Búsqueda en la fila de Crear y Refrescar. | RF-1, RF-2, RF-22, RF-24, RF-25 |
| `main_window.py` | `MarcoPrincipal.mostrar` llama a `vista.al_mostrar()` si la vista tiene ese método, después de mostrarla. | RF-26 |
| `controllers/turno_controller.py` | `cancelar_turno` y `registrar_inasistencia` nuevos, que pasan `datetime.now()`. Se va `cambiar_estado_turno`. | RF-9 |
| `controllers/especialidades_controller.py` | Delega en `GestorEspecialidad` con `boundary.persistence` (como `medicos_controller.py`). Ya no importa `data/database.py` ni escribe SQL. `eliminar` pasa a `dar_de_baja`. | RF-24, RF-28, RF-30, RNF-3 |
| `controllers/medicos_controller.py` | `listar_especialidades_activas()` devuelve `{"id", "nombre", "descripcion"}`, las claves que ya usa Crear médico (`crear_medico_dialog.py:109-113`). | RF-26 |
| `dialogs/crear_medico_dialog.py` | `_cargar_especialidades` usa `self.controller.listar_especialidades_activas()`. Deja de importar `data/database.py`, que solo usaba ahí (`:124`). | RF-26, RNF-3 |
| `dialogs/programar_turno_dialog.py` | `_obtener_especialidades_directo` usa `self.controller.obtener_especialidades()` (TurnoController → GestorTurno → `TurnoDAO.listar_especialidades`), dentro del mismo `try` que hoy. Las otras consultas del archivo no se tocan (spec 004). | RF-26, RNF-3 |

### `data/` y documentación
| Archivo | Cambio |
| --- | --- |
| `data/sql/create.sql` | Columna e índice `activo` en `especialidad` (ver arriba). |
| `docs/domain.md` | Las especialidades se dan de baja y no se borran; para darlas de baja no puede haber médicos activos asignados. Cancelar e inasistencia manual pasan por `Turno` y quedan en `cambio_estado`. Hoy el archivo dice que los cambios se guardan en esa tabla, pero nada escribe en ella (búsqueda de `cambio_estado` en los `.py`: solo la clase). |
| `docs/constitution.md` | Principio 9: suma las especialidades a la lista. |
| `docs/architecture.md` | Deuda 2: salen `especialidades_controller.py` y `crear_medico_dialog.py` (de 7 archivos a 5). `data/database.py`: la usan 5 pantallas, ya no 6 (ver `grep "from data.database"`). `widgets/` suma `tabla_acciones.py`. |
| `docs/glosario.md` | Términos nuevos propuestos al final de este plan. |
| `specs/001-base-visual/spec.md` (`:108`, `:139`) y `plan.md` (`:64`) | "spec 002" pasa a "spec 005" para los colores de horario libre u ocupado. |
| `MEMORY.md` | Estado al cerrar cada tarea. |

**Nota sobre el criterio de finalización:** la spec pide cambiar la referencia a la spec 002 "en la excepción del test de colores fijados". `tests/test_fijados.py` no la menciona; el texto "hasta la spec 002" está en el comentario de `frontend/styles/paleta.py:65`. El plan cambia ese comentario.

## Diseño por pieza

### 1. `TablaConAcciones` (`frontend/widgets/tabla_acciones.py`)
Recibe una tabla (`ttk.Treeview`) ya creada por la vista, el recuadro donde van los botones y la lista de acciones. Cada acción tiene:
- texto;
- estilo: `"primary"`, `"danger"` o ninguno;
- función que la ejecuta con los valores de la fila elegida;
- función opcional que dice si está disponible para esa fila. Por defecto, siempre.

También recibe cuál es la acción principal (Enter) y cuál la de baja (Supr).

```
__init__(tabla, barra, acciones, principal, baja):
    tabla.configure(selectmode="browse")                       # RF-8: una sola fila
    por cada acción: botón en `barra`, pack a la izquierda, en orden          # RF-1
        estilo "primary" -> tb.Button(bootstyle="primary"); "danger" -> bootstyle="danger"; ninguno -> ttk.Button   # RF-3
        command = lambda: _ejecutar(i)
    tabla.bind("<<TreeviewSelect>>", actualizar_botones, add="+")            # RF-7, RF-10
    tabla.bind("<Return>" y "<KP_Enter>", lambda: _por_tecla(principal))     # RF-11
    tabla.bind("<Delete>" y "<KP_Delete>", lambda: _por_tecla(baja))         # RF-12
    actualizar_botones()                                                     # RF-5

fila_elegida() -> valores de tabla.selection()[0], o None

actualizar_botones():
    fila = fila_elegida()
    por cada acción i: habilitado = fila no es None y acción.disponible(fila)
        botón_i.state(["!disabled"] si habilitado si no ["disabled"])        # RF-5, RF-6, RF-7

recargar(filas):   # filas = lista de (clave, valores, etiquetas)
    elegida = tabla.selection()[0] si hay, si no None
    borrar todas las filas
    por cada fila: tabla.insert("", "end", iid=str(clave), values=valores, tags=etiquetas)
    si elegida y tabla.exists(elegida):                                       # RF-16
        tabla.selection_set(elegida); tabla.focus(elegida); tabla.see(elegida)
    si no: tabla.selection_set(())                                            # RF-17
    actualizar_botones()
    # no mueve el foco de teclado: si estaba en la tabla, sigue ahí (RF-17)

_ejecutar(i):
    fila = fila_elegida()
    si fila es None o el botón i está deshabilitado: no hacer nada           # RF-13
    acciones[i].funcion(fila)          # abre el diálogo o la confirmación; espera a que se cierre
    si la tabla sigue existiendo: tabla.focus_set()                          # RF-15

_por_tecla(i): _ejecutar(i); devolver "break"   # Tk no sigue con la tecla (la tabla usa Enter para abrir o cerrar ramas)
```

- **La clave de la fila es el identificador:** número de turno, número de paciente, matrícula o ID de especialidad. Así "misma fila" se comprueba con `tabla.exists(clave)` (Definiciones, RF-16).
- **Teclas de movimiento (RF-10):** no se toca nada. Las flechas de la tabla mueven el foco y la fila elegida, y eso dispara `<<TreeviewSelect>>`, que actualiza los botones. RePág y AvPág desplazan la tabla igual que hoy. Al recargar con fila elegida se llama a `tabla.focus(clave)` para que las flechas sigan desde esa fila.
- **Tab (RF-14):** los botones de la barra se crean antes que la tabla dentro del mismo recuadro, así que Tab pasa por la fila de herramientas, después por la barra y después por la tabla. Tk saltea los botones ttk deshabilitados. La barra espaciadora activa un botón ttk sin código extra. El indicador de foco es el de la spec 001 (`theme.py`).
- **Enter y Supr con el foco en un diálogo o en la búsqueda:** no actúan, porque las teclas están atadas a la tabla y no a la ventana (casos límite).

Cada vista arma su `TablaConAcciones` y en su carga llama a `recargar` en lugar de borrar e insertar filas. Esto cubre todos los casos de "recarga de la tabla": la búsqueda (`_repoblar_tabla`), Refrescar, Limpiar, los filtros, después de una acción y al cerrar un diálogo.

| Vista | Acciones (estilo) | Principal / baja | Disponible |
| --- | --- | --- | --- |
| Turnos | Atender (primary), Cancelar turno (danger), No asistió (danger) | Atender / Cancelar turno | Las tres: `id in self._con_acciones` (ver 2) |
| Pacientes | Modificar (primary), Historial (sin rol), Dar de baja (danger) | Modificar / Dar de baja | Siempre |
| Médicos | Modificar (primary), Dar de baja (danger) | Modificar / Dar de baja | Siempre |
| Especialidades | Modificar (primary), Dar de baja (danger) | Modificar / Dar de baja | Siempre |

Las funciones de cada acción son las de hoy, que ya no reciben el clic: `_atender_turno`, `_cancelar_turno`, `_marcar_inasistencia`, Modificar de cada sección, `_ver_historial_paciente`, `_dar_de_baja_paciente`, `_dar_de_baja_medico`. Arman el mismo `turno_data`, `paciente_data` o `medico_data` con los valores de la fila (RF-4). La excepción es Especialidades, que pasa a `_dar_de_baja_especialidad` (diseño 5).

### 2. Turnos: qué turnos tienen acciones, y Cancelar/No asistió (RF-6, RF-9)

**Regla de "turno con acciones"** (`entities/turno.py`, función pura):
```
turno_con_acciones(estado, fecha, hoy):
    si fecha es None: fecha_pasada = False      # igual que hoy: si la fecha no se puede leer, no se la trata como pasada
    si no: fecha_pasada = fecha < hoy
    devolver estado == "Programado" y no fecha_pasada
```
En la carga de la tabla, `TurnosView` toma `hoy = self._hoy()` una sola vez y arma `self._con_acciones` con los ID que cumplen la regla. Así, al pasar la medianoche, el cálculo cambia en la siguiente recarga, como hoy (caso límite). La conversión de la fecha (`date.fromisoformat(str(...))` con su `except`) sigue en la vista, como hoy (`turnos_view.py:255-259`), porque es leer un texto de la tabla.

**Cancelar y No asistió** (`control/gestor_turno.py`):
```
cancelar_turno(id_turno, ahora):        _cambiar_estado(id_turno, Turno.cancelar, ahora)
registrar_inasistencia(id_turno, ahora): _cambiar_estado(id_turno, Turno.marcar_inasistencia, ahora)

_cambiar_estado(id_turno, transicion, ahora):
    registro = turno_dao.buscar_por_id(id_turno)
    si no hay registro: lanzar EntidadNoEncontradaError(f"Turno #{id_turno} no encontrado")
    turno = Turno(registro["id_turno"], registro["matricula"], registro["id_consultorio"], registro["id_agenda"],
                  registro["fecha"], _a_hora(registro["hora_inicio"]), _a_hora(registro["hora_fin"]),
                  registro["estado"], registro["id_paciente"], registro["id_especialidad"], registro["observaciones"] or "")
    anterior = turno.nombre_estado
    transicion(turno, ahora)              # Turno lanza EstadoInvalidoError si no está Programado
    cambio = turno.cambios[-1]
    resultado = turno_dao.cambiar_estado_con_registro(id_turno, anterior, cambio.estado.nombre, cambio.fecha_hora)
    si resultado es False:                # el estado en la base ya no era `anterior`
        lanzar EstadoInvalidoError(f"El turno #{id_turno} ya no está en estado '{anterior}'")
    si resultado es None: lanzar RuntimeError("No se pudo cambiar estado")
```
`cambiar_estado_con_registro` usa `Database.ejecutar_en_transaccion` con el `UPDATE ... AND estado = %s` y el `INSERT INTO cambio_estado`. Si otro usuario o la inasistencia automática cambió el turno entre la lectura y la escritura, el `UPDATE` no cambia ninguna fila: no se guarda nada y el usuario ve el motivo.

**En la pantalla** (`TurnosView`):
```
_cancelar_turno(fila):     # lo mismo para _marcar_inasistencia con sus textos de hoy
    (aviso de hoy si el estado es "Atendido", sin cambios)
    si messagebox.askyesno("Confirmar", f"¿Deseas cancelar el turno de {paciente}?"):
        ok, msg = ctrl.cancelar_turno(id)
        si ok: showinfo("Éxito", "✓ Turno cancelado correctamente")
        si no: showerror("Error", msg)
        _refresh()    # recarga en los dos casos; si la fila sigue, sigue elegida (RF-16)
```
`TurnoController.cancelar_turno` ya existe (`turno_controller.py:81-86`). Recibe `datetime.now()` y suma `except Exception` → `(False, "No se pudo cambiar estado")`, el texto que hoy da `cambiar_estado_turno` ante una falla. `registrar_inasistencia` es igual.

### 3. Colores por estado (RF-18 a RF-20)
`paleta.py`:
```
PALETA += {"estado_programado": "#1F5FAD", "estado_atendido": "#1E6B3A",
           "estado_cancelado": "#B42318", "estado_inasistencia": "#8A4B08"}
COLORES_ESTADO_TURNO = {"Programado": PALETA["estado_programado"], "Atendido": ..., "Cancelado": ..., "Inasistencia": ...}
PARES_ESTADO_TURNO = [(color, fondo) para cada color de COLORES_ESTADO_TURNO
                      para cada fondo en (superficie, fila_seleccionada, fila_hover)]    # 12 pares
```
`PARES_ESTADO_TURNO` queda aparte de `PARES_TEXTO_FONDO`, así el test de la spec 001 que cuenta 12 pares sigue igual.

`theme.py`:
- En `_aplicar_estilos_propios`, el estilo `Estados.Treeview` hereda todo de `Treeview` salvo el color de texto: `estilo.map("Estados.Treeview", foreground=[("disabled", PALETA["texto_deshabilitado"])])`, sin entrada para `selected`. En Tk, el color que el estilo fija para la fila seleccionada se impone al de la etiqueta de la fila. Sin esa entrada, la fila elegida conserva el color de su estado y el fondo #D7ECEE.
- `activar_colores_por_estado(tabla)`: `tabla.configure(style="Estados.Treeview")` y, por cada estado, `tabla.tag_configure(f"estado_{estado}", foreground=color)`.
- `etiqueta_estado(estado)` devuelve `"estado_<estado>"`, o `None` si el estado no está en `COLORES_ESTADO_TURNO`. En ese caso la fila sale con el texto normal (caso límite).

La fila bajo el mouse ya funciona con etiquetas que cambian solo el fondo y conservan las demás (`theme.py:263-265`). Por eso el color del texto se mantiene al pasar el mouse.

**Riesgo:** si con ttkbootstrap 2.2.7 el estilo derivado no hereda el borde de foco o la altura de fila, se copian explícitamente (`bordercolor` con `focus`, `rowheight=28`). Lo comprueban un test con `estilo.lookup` y la lectura del color de un píxel en la app.

### 4. Filtros y búsqueda en una fila (RF-21 a RF-23)
**Turnos:**
```
fila superior: [➕ Programar Turno] [🔄 Refrescar]   Fecha: [📅 Hoy ▾]   Estado: [✓ Programados ▾]
recuadro "Turnos":
    barra: [Atender] [Cancelar turno] [No asistió]
    tabla (ID, Paciente, Médico, Consult., Especialidad, Fecha, Horario, Estado)
```
- Dos `ttk.Combobox(state="readonly")`, armados con las listas `(valor, texto)` que hoy están en `turnos_view.py:31-35` y `:52-58`. La vista traduce el texto elegido al valor y llama a `obtener_turnos_con_doble_filtro(valor_fecha, valor_estado)`, igual que hoy.
- Arrancan en "📅 Hoy" y "✓ Programados". `<<ComboboxSelected>>` llama a `_refresh`.

**Pacientes, Médicos y Especialidades:**
```
[➕ Crear …] [🔄 Refrescar]   Buscar por nombre o ID: [__________] [✕ Limpiar]
Médicos suma:                 Filtrar por especialidad: [Todas ▾] [↻ Todas]
recuadro "… Registrados":
    barra: [Modificar] [Historial] [Dar de baja]          (Médicos: contador "Mostrando N médico(s)" a la derecha)
    tabla sin columna Acciones
```
Se sacan los `LabelFrame` "Buscar …" (`pacientes_view.py:26`, `medicos_view.py:33`, `especialidades_view.py:25`) y sus controles pasan al recuadro de Crear y Refrescar, con `pack(side="left")`. Las funciones de búsqueda, Limpiar, Todas y Refrescar no cambian.

**Ancho (RF-23):** sin "Acciones", las columnas suman 810 px en Turnos, 670 en Pacientes, 770 en Médicos y 550 en Especialidades. En 1100×640 la tabla de Turnos medía 908 (spec, Contexto), así que todas las columnas entran.

La fila de Médicos tiene más controles. Al implementarla se mide con `winfo_reqwidth()` contra el ancho disponible en 1100×640, en este orden, y se para en cuanto entra:
1. Achicar los campos: entrada de 30 a 20 caracteres, lista de 27 a 18.
2. Pasar los rótulos a "Buscar:" y "Especialidad:", como permite la tabla "Textos".

El mismo control se hace en las otras tres secciones. La altura pedida de cada tabla (`height`) se revisa para que todo entre en la ventana maximizada en la pantalla de referencia (1280×720 para la app; cubre 1366×768 y RF-19 de la 001). Esta spec gana alto en las cuatro secciones: saca un recuadro de búsqueda (en Turnos, dos de filtros) y suma una sola fila de barra.

### 5. Baja de especialidades (RF-24 a RF-30, RNF-3)
`GestorEspecialidad` (`control/`):
```
crear_especialidad(id, nombre, descripcion):
    especialidad = Especialidad(id, nombre, descripcion)                    # valida el nombre (ValidacionError)
    existente = dao.buscar_por_id(id)
    si existente y existente["activo"]:     lanzar DuplicadoError(f"Ya existe una especialidad con ID {id}")      # texto de hoy
    si existente y no existente["activo"]:  lanzar DuplicadoError(f"Ya existe una especialidad dada de baja con ID {id}")   # RF-28
    mismo_nombre = dao.buscar_por_nombre(especialidad.nombre)
    si mismo_nombre y no mismo_nombre["activo"]:
        lanzar DuplicadoError(f"Ya existe una especialidad dada de baja con el nombre '{especialidad.nombre}'")   # RF-28
    si no dao.insertar(id, especialidad.nombre, especialidad.descripcion): lanzar RuntimeError("No se pudo crear la especialidad")

modificar_especialidad(id, nombre, descripcion):
    existente = dao.buscar_por_id(id)
    si no existente o no existente["activo"]: lanzar EntidadNoEncontradaError(f"No se encontró especialidad con ID {id}")
    especialidad = Especialidad(id, nombre, descripcion)
    mismo_nombre = dao.buscar_por_nombre(especialidad.nombre)
    si mismo_nombre y mismo_nombre["id_especialidad"] != id y no mismo_nombre["activo"]: DuplicadoError(nombre dado de baja)   # RF-28
    si no dao.actualizar(...): lanzar RuntimeError("No se pudo modificar la especialidad")

dar_de_baja(id):
    existente = dao.buscar_por_id(id)
    si no existente o no existente["activo"]: lanzar EntidadNoEncontradaError(f"No se encontró especialidad con ID {id}")
    n = dao.contar_medicos_activos(id)
    si n > 0: lanzar ValidacionError(f"No se puede dar de baja. Hay {n} médico(s) activo(s) asignado(s)")   # RF-25
    si no dao.dar_de_baja(id): lanzar RuntimeError("No se pudo dar de baja la especialidad")             # RF-24

listar_activas(): devolver dao.listar_activas()                                                      # RF-26
```
- **Nombre de una especialidad activa repetido:** hoy la clave única hace fallar el `INSERT`, `ejecutar_consulta` devuelve `None` y la pantalla muestra "No se pudo crear la especialidad" (`especialidades_controller.py:47-50`). El plan lo deja igual (RF-31). Modificar también: el `UPDATE` sin cambios devuelve 0 filas y hoy muestra "No se pudo modificar la especialidad" (`especialidades_controller.py:81-84`); se conserva.
- **`EspecialidadesController`:** valida igual que hoy ("Faltan datos obligatorios", "El ID debe ser un número"). Traduce `DuplicadoError`, `ValidacionError` y `EntidadNoEncontradaError` a `(False, str(e))`, `RuntimeError` a su texto y cualquier otro error a `f"Error: {e}"`. `listar()` devuelve las mismas claves que hoy: `id`, `nombre`, `descripcion`.
- **Pantalla:** `_dar_de_baja_especialidad(fila)` muestra `askyesno("Confirmar", "¿Deseas dar de baja la especialidad '<nombre>'?")`. Si sale bien, `showinfo("Éxito", "✓ Especialidad '<nombre>' dada de baja correctamente")` y recarga; la fila desaparece (RF-17). Si falla, `showerror("Error", msg)`, como hoy.
- **Listas (RF-26):**
  - Filtro de Médicos y Crear médico: `MedicosController` → `GestorMedico` → `EspecialidadDAO.listar_activas`.
  - Programar turno: `TurnoController` → `GestorTurno` → `TurnoDAO.listar_especialidades` con `activo = 1`.
  - Tabla de Especialidades: `GestorEspecialidad.listar_activas`.
- **Filtro de Médicos al volver a la sección:**
  ```
  MedicosView.al_mostrar():  _cargar_especialidades()
  _cargar_especialidades():
      nombres = ["Todas"] + [e["nombre"] de ctrl.listar_especialidades_activas()]
      combo["values"] = nombres
      si especialidad_var.get() no está en nombres: especialidad_var.set("Todas"); _filtrar_medicos()
  ```
  Se llama al construir la vista, en `_refresh` (Refrescar) y desde `MarcoPrincipal.mostrar`. Refrescar ya vuelve el filtro a "Todas" (`medicos_view.py:323`) y eso no cambia.
- **Turnos y reportes (RF-27):** sin cambios. `TurnoDAO._QUERY_BASE` trae el nombre con `LEFT JOIN Especialidad` sin mirar `activo` (`turno_dao.py:31`), y las acciones de un turno no dependen de la especialidad.
- **Ningún borrado (RF-30):**
  - Se van los tres métodos con `DELETE`.
  - En la base, ninguna clave foránea borra una especialidad al borrar otro registro: `especialidad` no apunta a ninguna tabla (`create.sql:21-28`).
  - Las claves que apuntan a ella (`medico_especialidad` con `ON DELETE CASCADE`, `turno` con `ON DELETE SET NULL`, `create.sql:59` y `:163`) solo actuarían si se borrara una especialidad, y ya no queda camino para hacerlo. Ver "Para decidir", punto 3.

## Excepciones de negocio (`entities/exceptions.py`, sin clases nuevas)
| Excepción | Quién la lanza | Cuándo |
| --- | --- | --- |
| `EstadoInvalidoError` | `Turno.cancelar` / `Turno.marcar_inasistencia` | El turno no está Programado (RF-9). |
| `EstadoInvalidoError` | `GestorTurno._cambiar_estado` | El estado en la base cambió entre la lectura y la escritura (RF-9). |
| `EntidadNoEncontradaError` | `GestorTurno` | El turno no existe. |
| `EntidadNoEncontradaError` | `GestorEspecialidad.modificar_especialidad` / `dar_de_baja` | No existe o ya está dada de baja. |
| `DuplicadoError` | `GestorEspecialidad.crear_especialidad` | El ID ya existe (activa o dada de baja) o el nombre es de una dada de baja (RF-28). |
| `DuplicadoError` | `GestorEspecialidad.modificar_especialidad` | El nombre nuevo es de otra especialidad dada de baja (RF-28). |
| `ValidacionError` | `GestorEspecialidad.dar_de_baja` | Hay médicos activos asignados (RF-25). |
| `ValidacionError` | `Especialidad` | Nombre vacío (ya existe hoy). |

Las fallas de la base siguen como hoy: `RuntimeError` con un texto, igual que `programar_turno` (`gestor_turno.py:65`) y `registrar_medico` (`gestor_medico.py:45`).

## Decisiones (con la alternativa descartada)
1. **Una sola pieza `TablaConAcciones` para las cuatro tablas, en `frontend/widgets/`.**
   - Descartado: repetir la barra, las teclas y la regla de selección en cada vista. Serían 4 copias de lo mismo y 4 lugares donde pueden diferir.
   - Descartado: una subclase de `ttk.Treeview`. Obliga a cambiar cómo cada vista crea su tabla y mezcla la tabla con los botones.
2. **La clave de cada fila de Tk es su identificador.**
   - Descartado: buscar la fila recorriendo los valores después de recargar. Es más código y depende de la columna donde está el identificador.
3. **"Turno con acciones" es una función pura en `entities/turno.py` que recibe `hoy`, y la vista la evalúa en cada recarga.**
   - Descartado: dejar la comparación en la pantalla (`turnos_view.py:153-160`, `:256-262`). Es una regla de negocio y no se podría probar sin ventana.
   - Descartado: evaluarla al presionar el botón. Cambiaría el comportamiento de medianoche, que la spec quiere igual que hoy.
4. **Cancelar y No asistió arman un `Turno` y guardan el estado y el registro del cambio juntos, con `UPDATE ... AND estado = <anterior>` en una sola transacción.**
   - Descartado: dos llamadas a `ejecutar_consulta`, que confirman por separado. Si la segunda falla, queda un cambio de estado sin registro.
   - Descartado: registrar el cambio solo en `Turno.cambios`. Esa lista se pierde al terminar la llamada, así que "deja registrado el cambio" no se cumpliría (ver "Para decidir", punto 2).
5. **`ahora` llega como parámetro al gestor y a `Turno`.** Los tests fijan la fecha y hora del cambio. El controlador pasa `datetime.now()`.
   - Descartado: tomar la hora dentro de `CambioEstado`. Es lo que hace hoy y no deja comprobar qué hora se guarda.
6. **El color va en el texto con etiquetas por estado, en un estilo `Estados.Treeview` sin color de texto para la fila seleccionada.**
   - Descartado: pintar el fondo de la fila. La spec pide color de texto, y el fondo choca con el de la fila elegida y la fila bajo el mouse.
   - Descartado: dejar el estilo base. La fila elegida perdería su color, contra RF-18.
   - Se aplica solo a Turnos para no tocar las otras 8 tablas.
7. **Baja lógica con una columna `activo`, como `medico` y `paciente`.**
   - Descartado: una columna con la fecha de baja. Ninguna otra tabla la usa, y la spec no pide saber cuándo.
   - Descartado: mover las dadas de baja a otra tabla. Rompería las claves de `turno` y `medico_especialidad`.
8. **El nombre repetido se compara en la base (`WHERE nombre = %s`).**
   - Descartado: comparar en Python con `lower()`. No sigue la misma regla de acentos que la clave única de la base, así que podría dejar pasar un nombre que la base rechaza (o al revés).
9. **Programar turno sigue pidiendo las especialidades a `TurnoController` (ya lo recibe), con el filtro en `TurnoDAO.listar_especialidades`.**
   - Descartado: que `TurnoController` arme además un `GestorEspecialidad`. Suma otro gestor al controlador y deja sin uso `GestorTurno.obtener_especialidades` y `TurnoDAO.listar_especialidades`.
   - Costo: la condición `activo = 1` queda en dos DAOs. Lo cubre el test de RNF-3/RF-26 sobre el SQL.
10. **`MarcoPrincipal.mostrar` llama a `al_mostrar()` de la vista si existe.**
    - Descartado: atar `<Map>` en la vista de Médicos. También se dispara al construir y al restaurar la ventana, no solo al cambiar de sección.
    - Descartado: recargar la lista en cada búsqueda. Haría consultas de más.
11. **Las reglas de especialidades pasan enteras a `GestorEspecialidad`, y el controlador queda sin SQL** (RNF-3).
    - Descartado: mover solo la baja. El alta y la modificación necesitan saber si el ID o el nombre son de una dada de baja (RF-28), y esa consulta estaría en la pantalla.

## Tests (pytest; `python -m pytest tests/ -q`)
Los que abren ventanas usan una sola ventana raíz oculta por archivo y se saltean si no hay pantalla, como `tests/test_ventana_principal.py:26-38`. Los que simulan teclas muestran la ventana durante el test y le dan el foco con `focus_force()`, como `test_atajo_no_escribe` (`:249-270`). Ninguno usa la base:
- Los gestores reciben DAOs `MagicMock(spec=...)`.
- Las vistas reciben controladores falsos con `monkeypatch` sobre el módulo de la vista (`TurnoController`, `PacientesController`, `MedicosController`, `EspecialidadesController`, y `Database` en `medicos_view`).
- Los diálogos se reemplazan por uno falso que abre una ventana y la cierra enseguida, así `wait_window` vuelve.
- `messagebox.askyesno`, `showinfo` y `showerror` se reemplazan por funciones que anotan la llamada y devuelven la respuesta elegida.

| Test | Qué comprueba | RF |
| --- | --- | --- |
| `test_entities.py::test_turno_con_acciones` (nuevo) | Programado hoy / futuro → sí. Programado pasado, Atendido, Cancelado, Inasistencia → no. Fecha `None` y Programado → sí. | RF-6 |
| `test_entities.py::test_cancelar_con_ahora` (nuevo) | `cancelar(ahora=…)` y `marcar_inasistencia(ahora=…)` guardan esa fecha y hora en `cambios[-1]`. Sin `ahora` funciona como hoy. | RF-9 |
| `test_gestor_turno.py` (se actualizan los de cancelar e inasistencia) | Programado → `cambiar_estado_con_registro(1, "Programado", "Cancelado", ahora)` (y con "Inasistencia"). Atendido o Libre → `EstadoInvalidoError` sin llamar al DAO. DAO devuelve `False` → `EstadoInvalidoError`; `None` → `RuntimeError`. Hora como `timedelta` (como la da MySQL) → no falla. | RF-9 |
| `test_gestor_especialidad.py` | Alta: ID activo, ID dado de baja, nombre dado de baja y alta correcta con el ID cargado. Modificación: nombre de otra dada de baja → error; su propio nombre → bien; no existe o dada de baja → `EntidadNoEncontradaError`. Baja: 2 médicos activos → `ValidacionError` con el texto exacto; 0 → `dar_de_baja(id)`. `EspecialidadDAO` no tiene `eliminar`. | RF-24, RF-25, RF-28, RF-30 |
| `test_gestor_medico.py::test_listar_especialidades_activas` (nuevo) | Delega en `listar_activas`. | RF-26 |
| `test_paleta.py::test_pares_estado_turno` (nuevo) | Los 12 pares dan ≥ 4,5 y son exactamente los de la tabla de la spec. | RF-19 |
| `test_paleta.py::test_paleta_valores_de_la_spec` (se actualiza) | El conjunto suma #1F5FAD, #1E6B3A y #8A4B08 (#B42318 ya estaba). | RF-20 |
| `test_fijados.py` (sin cambios) | Ninguna pantalla escribe los colores de estado. | RF-20 |
| `test_ventana_principal.py::test_boton_deshabilitado_con_paleta` (se amplía) | `danger.TButton` deshabilitado también usa #F5F7F8 / #D9E2E7 / #66717E. | RF-3 |
| `test_ventana_principal.py::test_al_mostrar` (nuevo) | Una sección falsa con `al_mostrar` se llama al mostrarla y no al volver a la misma sección. | RF-26 |
| `test_tabla_acciones.py` | Sin fila elegida, todo deshabilitado. Al elegir una, se habilitan las disponibles. `disponible` en falso deshabilita solo esa. Estilos `primary.TButton` / `danger.TButton` / `TButton`. `selectmode == "browse"`, y elegir otra fila con la operación de Tk para sumar a la selección deja una sola. `<Down>` cambia la fila y los botones. Enter y Enter numérico → principal; Supr y Supr numérico → baja. Con el botón deshabilitado, la tecla no hace nada. Después de la acción (o con "No") el foco vuelve a la tabla. Recargar con la fila en otra posición la deja elegida, con foco de fila y a la vista (`bbox` no vacío). Recargar sin la fila → nada elegido, botones deshabilitados, foco en la tabla. | RF-3, RF-5, RF-7, RF-8, RF-10 a RF-13, RF-15 a RF-17 |
| `test_vistas_secciones.py` | Por vista: textos y orden de la barra. Columnas sin "Acciones". Un clic no llama a ninguna acción. Turnos con un turno de cada estado y uno pasado, con `hoy` fijo → habilitación esperada. Enter y Supr llaman al diálogo o a la confirmación de cada sección. Cancelar con el controlador falso respondiendo error → `showerror` y recarga. Tags de color por estado y estado desconocido sin tag. `Estados.Treeview` sin `selected` en el color de texto y con el borde de foco. Filtros: arrancan en Hoy/Programados y cada opción pide el par de valores correcto. La búsqueda está en el mismo recuadro que Crear. Médicos: `al_mostrar` sin la especialidad elegida vuelve a "Todas". | RF-1, RF-2, RF-4, RF-6, RF-9, RF-11, RF-12, RF-18, RF-21, RF-22, RF-26 |
| `test_sin_borrado_especialidad.py` | Ningún `.py` del repo tiene `DELETE FROM Especialidad` (sin importar mayúsculas). Ningún archivo de `frontend/` tiene `FROM`, `INTO` o `UPDATE` seguidos de `Especialidad` (quedan los `JOIN` de spec 004). `create.sql` crea `especialidad` con `activo`. La migración existe, empieza con `SET NAMES utf8mb4;` y agrega `activo`. | RF-29, RF-30, RNF-3 |
| `test_esquema.py`, `test_imports.py` (sin cambios) | Los DAOs usan tablas que existen; todos los módulos importan. | RF-31 |

**A mano** (puerta 2 del manifiesto), contra la base descartable `turnero-mysql` (`DB_PORT=3307`) con la migración aplicada. Los pasos que borran o cambian datos no se hacen sobre `hospital_db`.
- RF-3, RF-14: Tab en las cuatro secciones; un botón habilitado y uno deshabilitado.
- RF-18: color del texto leído en una fila normal, una elegida y una bajo el mouse.
- RF-23: los dos casos, los dos en el equipo de desarrollo (150 %) sin cambiar resolución ni escala: ventana achicada al mínimo (la app la ve de 1100×640) y maximizada (la app ve 1280×720 por `high_dpi=False`), con una captura por sección en cada uno. RF-31: RF-19 de la 001 con la ventana maximizada en el equipo, en las cinco secciones.
- RF-24, RF-25: en la base, el registro sigue con `activo = 0`. Con un médico dado de baja como único asignado, la baja se acepta.
- RF-26, RF-27: dar de baja con el filtro de Médicos puesto en esa especialidad, volver a Médicos, abrir Crear médico y Programar turno, y revisar un turno de esa especialidad.
- RF-29: contar las especialidades activas antes y después de correr la migración sobre una copia con datos.
- RF-9: cancelar y marcar inasistencia, y revisar la fila nueva en `cambio_estado`.
- RF-31: recorrido completo.

## Cobertura de RF
| RF | Dónde |
| --- | --- |
| RF-1, RF-3 | `tabla_acciones.py` (botones y estilos) + cada vista (lista de acciones); `theme.py` ya tiene el deshabilitado |
| RF-2 | Las cuatro vistas (sin columna ni `_on_tree_click`) |
| RF-4 | Las cuatro vistas (mismas funciones de hoy) |
| RF-5, RF-7, RF-8 | `tabla_acciones.py` |
| RF-6 | `entities/turno.py` (`turno_con_acciones`) + `turnos_view.py` |
| RF-9 | `entities/turno.py`, `gestor_turno.py`, `turno_dao.py`, `database.py`, `turno_controller.py`, `turnos_view.py` |
| RF-10 a RF-17 | `tabla_acciones.py` |
| RF-18 | `paleta.py`, `theme.py` (`Estados.Treeview`, etiquetas), `turnos_view.py` |
| RF-19, RF-20 | `paleta.py`, `test_paleta.py`, `test_fijados.py` |
| RF-21 | `turnos_view.py` |
| RF-22, RF-23 | `pacientes_view.py`, `medicos_view.py`, `especialidades_view.py`, `turnos_view.py` y revisión manual |
| RF-24, RF-25, RF-28 | `gestor_especialidad.py`, `especialidad_dao.py`, `especialidades_controller.py`, `especialidades_view.py` |
| RF-26 | `especialidad_dao.py`, `turno_dao.py`, `gestor_medico.py`, `medicos_controller.py`, `medicos_view.py`, `main_window.py`, `crear_medico_dialog.py`, `programar_turno_dialog.py` |
| RF-27 | Sin cambios en `turno_dao._QUERY_BASE` ni en reportes |
| RF-29 | `migrations/001_especialidad_activo.sql`, `create.sql` |
| RF-30 | Se borran los tres caminos con `DELETE`; `test_sin_borrado_especialidad.py` |
| RF-31 | Tests existentes + recorrido manual |
| RNF-1 | Todos los textos nuevos en español (tabla "Textos" de la spec) |
| RNF-2 | La columna Estado sigue escrita (`turnos_view.py`) |
| RNF-3 | `especialidades_controller.py`, `crear_medico_dialog.py`, `medicos_view.py` (`_cargar_especialidades`), `programar_turno_dialog.py` (`_obtener_especialidades_directo`) |

## Decididas por el usuario (2026-12-04, al aprobar el plan)
Se aprobaron las tres opciones recomendadas:
1. **Archivos nuevos y migración: aprobados.** `frontend/widgets/tabla_acciones.py`, los cuatro archivos de tests nuevos y `data/sql/migrations/001_especialidad_activo.sql`. La migración se corre primero en la base descartable `turnero-mysql` (`DB_PORT=3307`) y, al cerrar la spec, en `hospital_db` (permiso dado). Hasta ese cierre, la app con el código nuevo se prueba contra `turnero-mysql`: en `hospital_db` sin la migración las listas de especialidades quedan vacías.
2. **"Deja registrado el cambio" (RF-9) = una fila en la tabla `cambio_estado`, solo para Cancelar turno y No asistió.** La tabla existe (`create.sql:169-179`), pero hoy ningún código escribe en ella. Programar, Atender y la inasistencia automática siguen sin escribir ahí: queda como deuda para otra spec y se anota en `docs/architecture.md` al cerrar. Descartado: solo `Turno.cambios` en memoria, que se pierde al terminar la llamada.
3. **Las claves foráneas que apuntan a `especialidad` no se tocan.** `medico_especialidad` (`ON DELETE CASCADE`) y `turno` (`ON DELETE SET NULL`) quedan igual: sin caminos de borrado en el código, RF-30 se cumple. Descartado: pasarlas a `ON DELETE RESTRICT` en la misma migración; la spec deja el borrado en cascada fuera de alcance.

## Visto de paso (no se cambia en esta spec)
- `_dar_de_baja_paciente` muestra el éxito sin mirar la respuesta de `dar_de_baja_paciente`, que devuelve `(False, msg)` si el paciente no existe (`pacientes_view.py:207-208`, `pacientes_controller.py:48-56`).
- Modificar una especialidad sin cambiar nada muestra "No se pudo modificar la especialidad", porque el `UPDATE` no cambia filas (`especialidades_controller.py:78-84`). Se conserva por RF-31.

## Términos para el glosario (propuesta)
| Término | Qué es, en simple | Dónde |
| --- | --- | --- |
| Transacción | Varios cambios en la base que se guardan todos juntos o ninguno. | `boundary/persistence/database.py` (`ejecutar_en_transaccion`), usado por `TurnoDAO.cambiar_estado_con_registro` |
| Migración (de base de datos) | Archivo SQL que cambia la estructura de una base que ya tiene datos, sin volver a crearla. | `data/sql/migrations/001_especialidad_activo.sql` |
| Baja lógica | Marcar un registro como inactivo (`activo = 0`) en lugar de borrarlo. | `MedicoDAO.dar_de_baja`, `EspecialidadDAO.dar_de_baja`, principio 9 de `docs/constitution.md` |

## Cambios
- 2026-12-04 — Plan aprobado por el usuario con las tres decisiones recomendadas (sección "Decididas por el usuario"): archivos nuevos y migración aprobados, con permiso para correrla en `hospital_db` al cerrar; RF-9 registra en `cambio_estado` solo Cancelar turno y No asistió (el resto queda como deuda); las claves foráneas hacia `especialidad` no se tocan.
- 2026-12-04 — Referencia de tamaño aprobada por el usuario (spec, RF-23 y RF-31): se comprueba en el equipo de desarrollo (1920×1080 al 150 %; la app ve 1280×720) en lugar de 1366×768 al 100 %. La migración 001 se corrió en `hospital_db` el mismo día, después de T4 y antes de T5, a pedido del usuario (6 especialidades antes y después, todas activas).

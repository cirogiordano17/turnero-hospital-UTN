# Plan 001 — Base visual
Spec: `specs/001-base-visual/spec.md` (aprobada). Cubre RF-1 a RF-20, RNF-1 y RNF-2.

## Resumen
Se cambia solo la capa `frontend/`. Entran cuatro piezas:
- un tema propio con ttkbootstrap, armado con la paleta de la spec;
- un archivo único con la paleta, las fuentes, los tamaños y el cálculo de contraste;
- una ventana principal nueva, con barra lateral, encabezado y atajos;
- el reemplazo de los colores y fuentes fijados en las pantallas y diálogos.

No cambian `entities/`, `control/`, `boundary/persistence/` ni `boundary/services/`. No hay SQL nuevo ni migración. Tampoco se lanzan excepciones de negocio nuevas.

## Para aprobar junto con el plan (AGENTS.md: "Preguntá antes")

**Dependencias**
- Entra `ttkbootstrap==2.2.7`, la versión fijada en T1.
  - Pide `pillow>=10,<14`. La Pillow 12.2.0 que ya está instalada (la usa matplotlib) cumple. T1 funcionó con Python 3.13.7 y Tk 8.6.15.
- Salen `sv-ttk` (hoy en `frontend/styles/theme.py:2`) y `tkcalendar` (hoy en `frontend/dialogs/filtro_fechas_dialog.py:3`). La app deja de importarlas; desinstalarlas del entorno es opcional.

**Archivos nuevos**
| Archivo | Para qué |
| --- | --- |
| `docs/decisions/002-ttkbootstrap.md` | ADR de la biblioteca (T2). |
| `frontend/styles/paleta.py` | Único lugar de la paleta, fuentes, tamaños, pares de contraste y la función de contraste. No importa Tkinter. |
| `tests/test_paleta.py` | Contraste de los pares y colores del tema dentro de la paleta (RF-12, RF-13). |
| `tests/test_fijados.py` | Busca colores y fuentes fijados fuera de `frontend/styles/` (RF-10, RF-11, RF-14). |
| `tests/test_ventana_principal.py` | Barra lateral, encabezado, atajos y tamaño mínimo (RF-1 a RF-9, RF-17, RF-18, RNF-2). |
| `docs/historial/AAAA-MM-DD-base-visual.md` | Detalle del cierre, como en las fases anteriores (T10). |

La prueba técnica de T1 se hizo fuera del repo (en una carpeta temporal y un entorno virtual aparte) y no se versiona.

La ayuda para pintar la fila bajo el mouse (hallazgo de T1) no suma un archivo nuevo: va en `frontend/styles/theme.py` (ver decisión 10).

**Archivos que se modifican**
| Archivo | Cambio | RF |
| --- | --- | --- |
| `frontend/styles/theme.py` | Registra y activa el tema "clinica_serena" con ttkbootstrap a partir de `paleta.py`, configura las fuentes con nombre y los estilos (barra lateral, encabezado, títulos de recuadro, foco, estados de los botones, fila seleccionada). Suma `activar_fila_bajo_mouse(tabla)`. | RF-2, RF-10 a RF-14 |
| Las 9 tablas: `turnos_view.py:71`, `pacientes_view.py:39`, `medicos_view.py:69`, `especialidades_view.py:38`, `agregar_receta_dialog.py:64`, `atender_turno_dialog.py:131`, `ver_historial_dialog.py:29`, `ventana_tabla_especialidades.py:21`, `ventana_tabla_turnos_medico.py:25` | Una línea `activar_fila_bajo_mouse(self.tree)` después de crear la tabla. Se hace en la misma tarea que limpia cada archivo (T7, T8, T9). | RF-10 |
| `frontend/main_window.py` | Ventana de ttkbootstrap, maximizada y con tamaño mínimo. Reemplaza las pestañas por la clase `MarcoPrincipal` (barra lateral, encabezado, contenedor de secciones, atajos). | RF-1 a RF-9, RF-17, RF-18, RNF-2 |
| `frontend/views/turnos_view.py` | La tabla pasa a colgar de su recuadro (hoy cuelga de la vista, `:71`). Se achica la altura pedida de la tabla para que entre a 1366×768. | RF-16, RF-19 |
| `frontend/views/reportes_view.py` | Se saca el título "Reportes" (`:21-30`), porque lo reemplaza el encabezado. Se achican los márgenes de los botones. | RF-8, RF-19 |
| `frontend/views/medicos_view.py` | Fuente del contador (`:65`). | RF-14 |
| `frontend/widgets/scrollable_frame.py` | Fondo del lienzo con color de la paleta. | RF-10 |
| ABM: `crear_/modificar_paciente_dialog.py`, `crear_/modificar_medico_dialog.py`, `crear_/modificar_especialidad_dialog.py` | Fuentes y colores de la paleta (45 fuentes Arial). | RF-10, RF-14 |
| Turnos: `programar_turno_dialog.py`, `atender_turno_dialog.py`, `agregar_receta_dialog.py`, `ver_historial_dialog.py` | Fuentes (32) y colores de la paleta. Los colores de libre/ocupado pasan a `paleta.py` como excepción provisoria. | RF-10, RF-14 |
| Reportes: `filtro_fechas_dialog.py`, `ventana_reporte_dialog.py`, `ventana_tabla_especialidades.py`, `ventana_tabla_turnos_medico.py` | `DateEntry` de ttkbootstrap con el mismo formato aaaa-mm-dd, botones ttk con estilos del tema y la paleta "flat UI" reemplazada (27 fuentes). | RF-10, RF-14, RF-15 |
| `AGENTS.md`, `manifest.md` | En la línea de stack, sv-ttk y tkcalendar se cambian por ttkbootstrap con su versión. | — |
| `docs/architecture.md` | `main_window.py` pasa a tener "barra lateral y encabezado" en lugar de pestañas, y `styles/` pasa a tener paleta y tema. | — |
| `docs/glosario.md` | Se suman "Contraste mínimo AA (WCAG 2.1)" (`frontend/styles/paleta.py`) y "Foco (de teclado)" (`frontend/main_window.py`, `frontend/styles/theme.py`). | Criterio de finalización |
| `docs/decisions/README.md` | Fila del ADR-002. | — |
| `MEMORY.md` | Estado al cerrar cada tarea. También se corrige la decisión "CustomTkinter" por ttkbootstrap. | — |

Los 7 archivos que usan `data/database.py` directo (deuda 2) solo se tocan en lo visual: no se mueve ninguna consulta (eso es la spec 004).

## Diseño por pieza

### 1. `frontend/styles/paleta.py` (RF-10 a RF-14)
Es un archivo de datos y funciones puras, sin Tkinter, así los tests lo importan sin abrir ventanas.
- `PALETA`: un diccionario con nombre → color, con los 17 usos de la tabla de la spec (por ejemplo `"barra_lateral": "#0B3B4F"`, `"principal": "#0F6E78"`, `"fila_seleccionada": "#D7ECEE"`).
- `PARES_TEXTO_FONDO`: una lista de tuplas `(texto, fondo)` con los 12 pares de texto de la spec, con mínimo 4,5 (RF-12).
- `PARES_FOCO`: una lista de tuplas `(indicador, fondo)` con los 5 pares de la tabla "Pares del indicador de foco" de la spec, con mínimo 3,0 (RF-13):
  - `principal` sobre `superficie` y sobre `fondo`;
  - `blanco` sobre `principal`, sobre `destructivo` y sobre `barra_lateral`.
- `COLORES_HORARIO_PROVISORIOS`: los colores actuales de libre y ocupado de Programar turno (`programar_turno_dialog.py:394-408`). Es la excepción de RF-10, con un comentario "hasta la spec 005" (antes decía "hasta la spec 002"; la spec 002 pasó el plazo a la 005).
- `FAMILIA = "Segoe UI"` y `FUENTES`: la lista cerrada de la spec → `texto (Segoe UI, 10)`, `etiqueta (Segoe UI Semibold, 10)`, `lateral (Segoe UI, 11)`, `titulo_recuadro (Segoe UI Semibold, 12)`, `titulo_encabezado (Segoe UI Semibold, 18)`.
- `contraste(color_a, color_b) -> float`: la fórmula WCAG 2.1.

```
luminancia(color):
    para cada canal r, g, b en 0..1:
        c = c/12.92 si c <= 0.03928, si no ((c+0.055)/1.055)^2.4
    devolver 0.2126*r + 0.7152*g + 0.0722*b
contraste(a, b):
    l1, l2 = mayor y menor de luminancia(a), luminancia(b)
    devolver (l1 + 0.05) / (l2 + 0.05)
```

### 2. `frontend/styles/theme.py` (RF-2, RF-10, RF-13, RF-14)
`aplicar_tema(root)`:
1. Registra el tema con `ThemeDefinition("clinica_serena", COLORES_TEMA, mode="light")` (de `ttkbootstrap.style.theme`) y `Style().register_theme(...)`, solo si `"clinica_serena"` no figura en `style.theme_names()`, y lo activa con `theme_use`. El control hace falta porque una segunda ventana raíz crea un `Style` nuevo (T1); importa para los tests, que pueden llamar a `aplicar_tema` más de una vez. Los 16 colores salen todos de `PALETA` (también los que ttkbootstrap exige y la app no usa, como `success`, `info` y `warning`):

   | Color del tema | Valor de `PALETA` |
   | --- | --- |
   | primary | principal |
   | danger | destructivo |
   | bg | fondo |
   | fg | texto |
   | secondary | texto_secundario |
   | border | bordes |
   | inputbg | campo |
   | inputfg | texto |
   | selectbg | fila_seleccionada |
   | selectfg | texto |
   | active | fila_hover |
   | dark | barra_lateral |
   | light | fondo |
   | success | principal |
   | info | principal |
   | warning | destructivo |

2. Configura las fuentes con nombre de Tk (`TkDefaultFont`, `TkTextFont`, `TkHeadingFont`, `TkMenuFont`) con `FUENTES["texto"]`, y los estilos `TLabelframe.Label` y `Treeview.Heading` con `titulo_recuadro` y `etiqueta`.
3. Define los estilos propios:
   - `Lateral.TButton` e `LateralActiva.TButton`: fondo `barra_lateral` / `principal`, texto `lateral_inactivo` / `blanco`;
   - `Encabezado.TFrame` y `Encabezado.TLabel`;
   - `Treeview`: fila seleccionada con `selectbg`/`selectfg` del tema (con `rowheight=28`, como hoy).
4. Indicador de foco (RF-13):
   - en campos de texto y tablas queda el de ttkbootstrap, que usa `primary` = `principal` (T1: se ve);
   - en los botones rellenos (`primary.TButton`, `danger.TButton`, `Lateral.TButton`, `LateralActiva.TButton`), `focuscolor` = `blanco`, que es lo que ttkbootstrap hace por defecto con los rellenos. Se fija explícitamente en los estilos laterales propios para no depender del valor por defecto.
5. Estados de los botones (decisión del usuario, ver "Dudas resueltas"). ttkbootstrap usa los estados `hover` y `pressed` (no `active`). `style.map` reemplaza la lista entera de cada propiedad, así que cada mapa repite también el estado `disabled` que trae el tema. Se mapean `background`, `darkcolor`, `lightcolor` y `bordercolor`:
   - `primary.TButton`: `hover` y `pressed` → `barra_lateral` (#0B3B4F);
   - `danger.TButton`: `hover` y `pressed` → `destructivo` (#B42318), sin cambio de color. Sin este mapa, ttkbootstrap lo pasa a un tono fuera de la paleta (T1);
   - `Lateral.TButton`: `hover` → `principal`.
6. El botón principal se crea con `bootstyle="primary"` (estilo `primary.TButton`), porque `TButton` sin estilo sale gris neutro (T1). Los botones que hoy no tienen rol (Refrescar, Limpiar, Cancelar que solo cierra) quedan con el estilo base o con `bootstyle="secondary"`. La equivalencia exacta se decide en cada tarea de pantallas, sin usar `danger` salvo para acciones que destruyen o cancelan datos.
7. `activar_fila_bajo_mouse(tabla)` (decisión 10):
   ```
   tabla.tag_configure("bajo_mouse", background=PALETA["fila_hover"])
   al <Motion> (bind con add="+"): fila = tabla.identify_row(y)
       si fila != fila_anterior: sacar "bajo_mouse" de fila_anterior
       si fila y fila no está en tabla.selection(): agregar "bajo_mouse" a fila   # la seleccionada conserva su color
   al <Leave> (add="+"): sacar "bajo_mouse" de fila_anterior
   ```
   Al recargar la tabla (`delete` + `insert`), las filas nuevas nacen sin la etiqueta, así que no queda pintada ninguna fila vieja. Hoy ninguna tabla usa etiquetas (`tag_configure` y `tags=` no aparecen en `frontend/`), así que no hay choque.

`COLORES_TEMA` (el diccionario del punto 1) queda expuesto para que el test compruebe que cada valor está en `PALETA`.

**Riesgo menor:** ttkbootstrap también usa `selectbg` (#D7ECEE) en barras de progreso, escalas y algunos bordes. Hoy la app no usa barras de progreso ni escalas. Si una spec posterior las suma, hay que revisar el contraste de ese uso.

### 3. `frontend/main_window.py` (RF-1 a RF-9, RF-17, RF-18, RNF-2)
La clase `MarcoPrincipal(ttk.Frame)` recibe:
- `secciones: list[tuple[str, Callable[[widget], ttk.Frame]]]`, que es nombre más función que construye la vista;
- `hoy: Callable[[], date] = date.today`, para que los tests pasen una fecha fija (regla de sdd-plan: la fecha como parámetro).

```
__init__(parent, secciones, hoy):
    barra lateral (Frame estilo barra_lateral), a la izquierda; un botón Lateral.TButton por sección, en orden
    encabezado (arriba a la derecha): etiqueta nombre (titulo_encabezado) y etiqueta fecha (texto_secundario)
    contenedor: por cada sección, vista = fabrica(contenedor); vista.grid(fila 0, col 0, sticky="nsew")
        -> se construyen todas al abrir, como hoy con las pestañas (RF-20)
    para n en 1..len(secciones): toplevel.bind(f"<Alt-Key-{n}>", lambda: mostrar(n-1); return "break")
    mostrar(0)                                                        # RF-5
mostrar(i):
    si i == activa: actualizar solo la fecha y salir                 # caso límite: atajo de la sección activa
    vistas[i].tkraise()                                               # no reconstruye: RNF-2, RF-6
    botón i -> LateralActiva.TButton; los demás -> Lateral.TButton   # RF-2
    encabezado.nombre = nombres[i]; encabezado.fecha = texto_fecha(hoy())   # RF-7, RF-9
texto_fecha(d: date) -> str: d.strftime("%d/%m/%Y")                  # función pura
tamano_minimo(ancho_pantalla, alto_pantalla) -> (min(1100, ancho), min(640, alto))   # función pura, RF-18
run_app():
    root = ventana de ttkbootstrap; root.title("Turnero Médico – Hospital DAO")        # RF-17
    aplicar_tema(root)
    root.minsize(*tamano_minimo(root.winfo_screenwidth(), root.winfo_screenheight()))
    root.state("zoomed")                                               # maximizada en Windows
    scheduler como hoy
    MarcoPrincipal(root, [("Turnos", TurnosView), ("Pacientes", PacientesView), ("Médicos", MedicosView),
                          ("Especialidades", EspecialidadesView), ("Reportes", ReportesView)])
```

Por qué el atajo se ata a la ventana principal (`toplevel.bind`) y no a toda la app (`bind_all`): Tk revisa las teclas en este orden: el widget, su clase, su ventana y "all". Atado a la ventana principal, el atajo no se dispara cuando el foco está en un diálogo (caso límite de la spec). Las clases de campo de texto de Tk no escriben nada con Alt+tecla y, además, el atajo devuelve "break" (RF-4).

### 4. Pantallas y diálogos (RF-8, RF-10, RF-14 a RF-16, RF-19)
- Cada `font=("Arial", …)` pasa a `font=FUENTES[...]`, con la equivalencia que sigue. Los tamaños 8 y 9 suben a 10.

  | Hoy | Pasa a |
  | --- | --- |
  | 8, 9 o 10 normal | `texto` |
  | 10 u 11 en negrita | `etiqueta` |
  | 12 a 14 | `titulo_recuadro` |
  | 16 o más | `titulo_encabezado` |

  En el lienzo de Programar turno, si "Disponible/Ocupado" no entra en 10 pt, se agranda la celda (cambio visual, no de lógica).
- Cada color fijado pasa a `PALETA[...]`:
  - `"gray"` → `texto_secundario`;
  - el "Sin medicamentos" en rojo de `agregar_receta_dialog.py:186` → `texto_secundario`, porque la spec reserva el destructivo para acciones que destruyen datos;
  - en la ventana del reporte, los encabezados → `barra_lateral`/`principal`, el total en verde → `principal`, el fondo → `fondo`/`superficie`.
- Los `tk.Button` del filtro de fechas pasan a `ttk.Button`: Generar con estilo principal, Cancelar con estilo secundario (no destructivo, porque solo cierra).
- `DateEntry` de ttkbootstrap con `date_format="%Y-%m-%d"` (`dateformat` está en desuso en 2.2.7). En 2.2.7 `get_date()` devuelve `datetime`: `_aceptar` le pasa `.date()` al callback, así sigue llegando un `date` como hoy con tkcalendar (RF-20). La comparación inicio > fin se hace con los `date`.
- Las ventanas emergentes nativas (`messagebox`), el selector de archivos y la ventana del gráfico no se tocan (spec, Definiciones).

## Decisiones (con la alternativa descartada)
1. **ttkbootstrap como biblioteca de temas** (decisión del usuario; va en ADR-002). Descartadas:
   - CustomTkinter, porque no tiene tabla y obliga a reescribir casi todos los widgets;
   - seguir con sv-ttk, porque su paleta está atada a su azul.
   
   T1 (hecha) confirmó que funciona con la versión 2.2.7: el tema, la Treeview y el DateEntry andan, así que no hizo falta la alternativa sv-ttk + `ttk.Style` propio.
2. **La paleta vive en `paleta.py` sin Tkinter, y `theme.py` la aplica.** Descartado: todo en `theme.py`, porque el test de contraste tendría que importar ttkbootstrap y los datos quedarían mezclados con la configuración de estilos.
3. **Sin `requirements.txt` en esta spec.** La versión exacta de ttkbootstrap queda en el ADR-002 y en la tabla de stack de `manifest.md`. Descartadas:
   - un `requirements.txt` solo con ttkbootstrap, porque un archivo con ese nombre se lee como la lista completa y sería falso;
   - fijar todas las dependencias ahora, porque es la deuda 7, que tiene su propio alcance (verificar 6 bibliotecas) y no la pide la spec.
4. **Las vistas no reciben su controlador por el constructor en la 001.** Los tests de navegación arman `MarcoPrincipal` con secciones falsas (frames vacíos), así que no hace falta construir las vistas reales. Descartado: inyección de controladores en las vistas, porque solo serviría para Pacientes y Turnos (Médicos y Reportes abren `data/database.py` por su cuenta, deuda 2), cambia la estructura sin que la spec lo pida y encaja mejor con la spec 004.
5. **Las secciones se construyen todas al abrir y se alternan con `tkraise`.** Descartado: construirlas la primera vez que se visitan. Cambiaría cuándo aparece un error de base y el comportamiento actual (RF-20).
6. **Detección de colores y fuentes fijados con el árbol de sintaxis de Python (`ast`), sin abrir ventanas.** Descartado: buscar con expresiones regulares sobre el texto, porque confunde comentarios con código y no distingue el argumento `font=`. Reglas del test, para cada `.py` de `frontend/` salvo `frontend/styles/`:
   - Falla si una constante de texto es un código `#RGB` o `#RRGGBB`.
   - Falla si un argumento con nombre de color (`bg`, `fg`, `background`, `foreground`, `fill`, `outline`, `activebackground`, `activeforeground`, `highlightbackground`, `highlightcolor`, `selectbackground`, `selectforeground`, `insertbackground`, `troughcolor`, `disabledforeground`, `focuscolor`) recibe un texto literal. Así se detectan "white", "red", "gray", etc. sin tener una lista de nombres.
   - Falla si el argumento `font=` recibe un literal (texto o tupla de literales).
   - No recorre `reports/` (decisión del usuario).
   
   Mientras se migran las pantallas, el test se parametriza por archivo y los que faltan quedan en una lista `PENDIENTES` marcada como `xfail(strict=True)`. Cuando un archivo queda limpio, el test obliga a sacarlo de la lista. Al final de T9 la lista queda vacía. Descartado: un test que falle hasta terminar, porque ninguna tarea se cierra con tests en rojo (constitución, punto 3).
7. **Los tests que crean ventanas se saltean si no hay pantalla.** Usan un fixture de módulo que crea una sola ventana de ttkbootstrap, oculta con `withdraw()`. Si Tk lanza `TclError` (sin pantalla, por ejemplo en un servidor Linux), hace `pytest.skip("sin pantalla")`. Cada test arma su `MarcoPrincipal` dentro de esa ventana y lo destruye al terminar. Se usa una sola ventana por módulo porque cada ventana raíz nueva crea un `Style` nuevo (T1). Si otro módulo de tests crea otra raíz, `aplicar_tema` no falla, porque registra el tema solo si no existe. Descartado: probar la navegación solo con funciones puras, porque RF-3 y RF-4 dependen de cómo Tk reparte las teclas y eso solo se ve con una ventana real.
8. **El atajo se ata a la ventana principal, no con `bind_all`** (ver diseño 3). Descartado: `bind_all`, porque cambiaría de sección aunque el foco estuviera en un diálogo.
9. **Los tamaños 8 y 9 suben a 10 pt.** La spec fija una lista cerrada. Descartado: sumar un tamaño "chico", porque saldría de la lista aprobada.
10. **La fila bajo el mouse se pinta con una función `activar_fila_bajo_mouse(tabla)` en `frontend/styles/theme.py`**, que cada una de las 9 tablas llama en una línea. Descartadas:
    - un archivo nuevo en `frontend/widgets/` (por ejemplo una clase `Tabla`), porque suma un archivo a aprobar y obliga a cambiar cómo se crea cada tabla;
    - repetir el `bind` en cada pantalla, porque serían 9 copias.
    
    Va en `theme.py` porque es solo apariencia y usa la paleta. Así queda fuera del recorrido de `test_fijados.py`, junto con el resto de los colores.
11. **El indicador de foco de los botones rellenos es blanco** (cambio de RF-13 aprobado por el usuario después de T1). Descartado: #0F6E78 en todos los elementos, porque sobre el botón principal, del mismo color, no se ve.

## Tests (pytest; `python -m pytest tests/ -q`)
| Test | Qué comprueba | Necesita pantalla | RF |
| --- | --- | --- | --- |
| `test_paleta.py::test_pares_cumplen_minimo` | Cada par de `PARES_TEXTO_FONDO` da ≥ 4,5. | No | RF-12 |
| `test_paleta.py::test_pares_foco_cumplen_minimo` | Cada par de `PARES_FOCO` da ≥ 3,0, y están los 5 pares de la spec. | No | RF-13 |
| `test_paleta.py::test_contraste_valores_conocidos` | `contraste("#FFFFFF", "#000000") == 21` y `contraste(x, x) == 1`. | No | RF-12 |
| `test_paleta.py::test_pares_usan_colores_de_la_paleta` | Cada color de los pares está en `PALETA`. | No | RF-10 |
| `test_paleta.py::test_colores_del_tema_en_la_paleta` | Cada valor de `theme.COLORES_TEMA` está en `PALETA`. | No (importa ttkbootstrap, no abre ventana) | RF-10, RF-11 |
| `test_paleta.py::test_fuentes_lista_cerrada` | `FUENTES` tiene exactamente los 5 usos y tamaños de la spec, todos con familia Segoe UI. | No | RF-14 |
| `test_fijados.py::test_sin_colores_ni_fuentes_fijados[archivo]` | Reglas de la decisión 6, un caso por archivo. | No | RF-10, RF-11, RF-14 |
| `test_ventana_principal.py::test_texto_fecha` | `texto_fecha(date(2026,12,3)) == "03/12/2026"`. | No | RF-7 |
| `test_ventana_principal.py::test_tamano_minimo` | `(1366,768)→(1100,640)` y `(1024,600)→(1024,600)`. | No | RF-18 |
| `test_ventana_principal.py::test_orden_y_seccion_inicial` | Los botones salen en orden y la sección 0 está activa al abrir. | Sí (se saltea) | RF-1, RF-5 |
| `test_ventana_principal.py::test_clic_marca_activa` | `invoke()` en el botón 3 → la sección 3 queda activa, su botón con estilo activo y el resto inactivo. | Sí | RF-2 |
| `test_ventana_principal.py::test_atajos` | `event_generate("<Alt-Key-n>")` para n = 1..5 → sección n−1 activa. | Sí | RF-3 |
| `test_ventana_principal.py::test_atajo_no_escribe` | Con un `ttk.Entry` con foco dentro de una sección falsa y Alt+2, la sección cambia y el texto del campo no cambia. | Sí | RF-4 |
| `test_ventana_principal.py::test_no_reconstruye` | Las funciones que construyen las vistas se llaman una sola vez aunque se cambie de sección varias veces. | Sí | RNF-2, RF-6 |
| `test_ventana_principal.py::test_encabezado_y_fecha` | Con `hoy` falso que devuelve dos fechas, el nombre y la fecha cambian al cambiar de sección. | Sí | RF-7, RF-9 |
| `test_ventana_principal.py::test_aplicar_tema_dos_veces` | Dos llamadas a `aplicar_tema` no fallan y el tema activo es "clinica_serena". | Sí | RF-10 |
| `test_ventana_principal.py::test_fila_bajo_mouse` | Con una tabla de 3 filas, los `<Motion>` simulados se procesan llamando a la función interna con el id de fila: la fila 1 tiene la etiqueta, al pasar a la 2 se le saca a la 1, una fila seleccionada no la recibe y `<Leave>` la saca. | Sí | RF-10 |
| `test_imports.py` (existente) | Todos los módulos importan sin sv-ttk ni tkcalendar. | No | RF-20 |

Se comprueban a mano (puerta 2 del manifiesto): RF-8, RF-13 (recorrer con Tab), RF-15, RF-16, RF-17, RF-19 (maximizada a 1366×768 con escala 100 %, una captura por sección) y el recorrido de RF-20.

## Cobertura de RF
| RF | Dónde |
| --- | --- |
| RF-1 a RF-7, RF-9 | `main_window.py` (`MarcoPrincipal`) + `theme.py` (estilos de la barra lateral) |
| RF-8 | `reportes_view.py` |
| RF-10, RF-11 | `paleta.py`, `theme.py`, pantallas y diálogos, `test_fijados.py` |
| RF-12, RF-13 | `paleta.py`, `theme.py` (color de foco), `test_paleta.py` |
| RF-14 | `paleta.py` (`FUENTES`), `theme.py` (fuentes con nombre), pantallas y diálogos |
| RF-15 | `filtro_fechas_dialog.py`, `ventana_reporte_dialog.py` |
| RF-16 | `turnos_view.py` |
| RF-17, RF-18 | `main_window.py` (`run_app`, `tamano_minimo`) |
| RF-19 | `turnos_view.py`, `reportes_view.py` y revisión manual |
| RF-20 | Sin cambios de lógica; `test_imports.py`, tests existentes, recorrido manual |
| RNF-1 | Los textos de la interfaz no cambian de idioma |
| RNF-2 | `MarcoPrincipal.mostrar` con `tkraise` |

## Dudas resueltas por el usuario
1. Botones al pasar el mouse o al presionarlos (2026-12-03): se usan colores de la paleta, no los tonos que calcula ttkbootstrap. T1 comprobó que se pueden fijar.
   - El principal pasa a #0B3B4F al pasar el mouse o presionar.
   - El destructivo queda #B42318 al pasar el mouse o presionar, sin color nuevo en la paleta. Hay que mapearlo explícitamente, porque si no ttkbootstrap lo cambia (T1).
2. Indicador de foco (2026-12-03): blanco sobre el relleno en los botones rellenos, #0F6E78 en el resto. Es el cambio de RF-13 (ver "Cambios" en la spec).

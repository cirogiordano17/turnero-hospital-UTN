# Arquitectura

## Capas
El código está organizado en tres capas: **Entity** (lo que el sistema sabe), **Control** (los casos de uso) y **Boundary** (lo que habla con el exterior: base de datos, email, PDF, pantalla).

```
entities/                 Clases del dominio y estados del turno. No conocen la base ni la pantalla.
  states/                 Un archivo por estado del turno y de la notificación.
  exceptions.py           Errores de negocio.
control/                  Gestor* = un caso de uso por método (programar_turno, cancelar_turno…).
  scheduler_notificaciones.py   Hilo que procesa recordatorios cada 5 minutos.
boundary/
  persistence/            Un DAO por tabla con todo el SQL; database.py maneja la conexión.
  services/               email_service.py (SMTP) y pdf_service.py (reportlab).
frontend/                 Tkinter.
  app.py                  Punto de entrada.
  main_window.py          Ventana principal: barra lateral, encabezado y atajos Alt+1 a Alt+5; arranca el scheduler.
  controllers/            Reciben los pedidos de la pantalla y llaman a control/.
  views/  dialogs/
  widgets/                tabla_acciones.py: barra de acciones de las tablas de Turnos, Pacientes, Médicos y Especialidades (botones, Enter y Supr, fila elegida al recargar).
  styles/                 paleta.py (colores, fuentes y contraste) y theme.py (tema "clinica_serena" de ttkbootstrap).
reports/                  Reportes y gráficos (matplotlib); los usa frontend/views/reportes_view.py.
data/
  sql/create.sql          Esquema completo; sql/inserts.sql datos ficticios; sql/migrations/ cambios para bases existentes.
  generar_turnos.py       Genera turnos libres de ejemplo a partir de las agendas.
  database.py             Conexión que usan 5 archivos de frontend/ y generar_turnos.py; lee config_db() (ver deuda 2).
tests/                    pytest; los Gestor* se prueban con DAOs falsos (MagicMock); test_imports.py carga todos los módulos.
```

## Cómo se conectan
- Los `Gestor*` reciben sus DAOs por el constructor (por ejemplo `GestorTurno(turno_dao, medico_dao, ...)`). Por eso en los tests se les pasa un `MagicMock` en lugar del DAO real y no hace falta base de datos.
- `config_db()` en `boundary/persistence/database.py` es la única fuente de los datos de conexión (lee el `.env`).
- `boundary/persistence/database.py` crea una sola instancia de `Database` para toda la app y se usa con `with db:` para abrir y cerrar la conexión.

## Deuda técnica conocida (verificada el 2026-12-03; 2, 3 y 10 revisadas el 2026-12-04)
1. ~~Código viejo duplicado~~ (`models/`, `gestores/`, `main.py`): borrado el 2026-12-03. Último commit que lo tiene: `789e704`.
2. **El frontend saltea `control/` en 5 archivos:** importan `data/database.py` (la conexión vieja) y hacen SQL directo: `frontend/dialogs/agregar_receta_dialog.py`, `atender_turno_dialog.py`, `programar_turno_dialog.py`, `frontend/views/medicos_view.py`, `reportes_view.py`. También `data/generar_turnos.py`. (`especialidades_controller.py` y `crear_medico_dialog.py` dejaron de usarla en la spec 002; pasarlos a todos por `control/` es la spec 004.)
3. **Inasistencia automática por SQL:** `TurnoDAO.marcar_inasistencias_vencidas` hace un `UPDATE` directo; no pasa por los estados de `Turno` ni registra el cambio en `cambio_estado` (ver deuda 10).
4. **Borrados en cascada:** en `create.sql`, borrar un paciente o un médico borra sus turnos, historiales y recetas (`ON DELETE CASCADE`).
5. **README desactualizado:** menciona `requirements.txt` (no existe), una carpeta raíz `turnero-hospital-UTN/` y una tabla de principios de diseño. (La sección de instalación de la base ya está al día.)
6. ~~Archivos sueltos en la raíz~~ (`turnos_pacientes.*`, `__init__.py`): borrados el 2026-12-03.
7. Sin `requirements.txt`: las versiones de las dependencias no están fijadas.
8. ~~Conexión vieja con valores fijos~~: desde el 2026-12-03 `data/database.py` toma los datos de `config_db()` (el `.env`), igual que `boundary/`. Sigue abriendo su propia conexión por pantalla; se borra cuando esas pantallas pasen por `control/` (deuda 2).
9. **`reports/` casi sin uso:** la app solo usa `reports/asistencia.py`. `exports.py`, `pacientes.py`, `periodos.py` y `turnos.py` no se llaman desde ningún lado y sus anotaciones de tipo apuntan a un módulo `medico` que no es `entities/medico.py`.
10. **`cambio_estado` incompleto:** desde la spec 002, cancelar y marcar inasistencia desde la pantalla guardan su fila en `cambio_estado` (`TurnoDAO.cambiar_estado_con_registro`). Programar (`TurnoDAO.programar`), atender (`frontend/dialogs/atender_turno_dialog.py`, con SQL propio) y la inasistencia automática (deuda 3) todavía cambian el estado sin guardarla.

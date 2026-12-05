# Dominio

Lo que hace hoy el sistema, verificado en el código. Si una spec cambia algo de esto, se actualiza este archivo.

## Entidades
| Entidad | Qué es | Dónde |
| --- | --- | --- |
| Médico | Se identifica por matrícula; tiene una o más especialidades. | `entities/medico.py`, tabla `medico`, `medico_especialidad` |
| Paciente | Datos personales y contactos (email, teléfono). | `entities/paciente.py`, tabla `paciente` |
| Especialidad | Cardiología, clínica, etc. Se da de baja (`activo = 0`); no se borra. | `entities/especialidad.py`, tabla `especialidad` |
| Consultorio | Lugar donde atiende un médico. | `entities/consultorio.py` |
| Agenda | Horario semanal de un médico en un consultorio (día, hora de inicio y fin). | `entities/agenda.py`, tabla `agenda` |
| Turno | Un horario concreto de un médico, con o sin paciente asignado. | `entities/turno.py`, tabla `turno` |
| Historial clínico | Diagnóstico y tratamiento que se cargan al atender un turno. | `entities/historial_clinico.py` |
| Receta | Medicamentos indicados en una atención; se exporta a PDF. | `entities/receta.py`, `entities/detalle_receta.py` |
| Notificación | Recordatorio por email de un turno. | `entities/notificacion.py`, tabla `notificacion` |

## Estados del turno
```
Libre ──programar──▶ Programado ──atender──────────▶ Atendido
                         │ ──cancelar─────────▶ Cancelado
                         └ ──marcar_inasistencia▶ Inasistencia
```
- Cada estado es una clase en `entities/states/` que solo tiene los métodos de las transiciones que permite.
- `Turno` (`entities/turno.py`) delega en su estado actual; si la transición no existe, lanza `EstadoInvalidoError`.
- Cada cambio se registra en `Turno.cambios` (clase `CambioEstado`). En la base, solo cancelar y marcar inasistencia desde la pantalla guardan esa fila en `cambio_estado`, junto con el estado nuevo y en una sola transacción (`GestorTurno._cambiar_estado`, `TurnoDAO.cambiar_estado_con_registro`). Programar, atender y la inasistencia automática todavía no la guardan (deuda 10 en `docs/architecture.md`).
- Atendido, Cancelado e Inasistencia son finales.

## Reglas
- Programar: el turno tiene que estar Libre y el paciente tiene que existir (`control/gestor_turno.py`).
- Cancelar y marcar inasistencia desde la pantalla: el turno tiene que estar Programado en la base; si cambió mientras la tabla estaba abierta, la transición es inválida y no se guarda nada (`control/gestor_turno.py`).
- Inasistencia automática: los turnos Programados con fecha anterior a hoy pasan a Inasistencia (`TurnoDAO.marcar_inasistencias_vencidas`).
- Turnos libres que se ofrecen: desde hoy en adelante, sin los de hoy cuya hora ya pasó.
- Recordatorio: al programar se crea una notificación para 24 h antes del turno, con el contacto principal del paciente o un email cargado a mano (`control/gestor_notificacion.py`). Un proceso en segundo plano revisa las pendientes cada 5 minutos (`control/scheduler_notificaciones.py`).
- Estados de la notificación: Pendiente → Enviada, o Pendiente → Error (`entities/states/notificacion_*.py`).
- Baja de especialidad: solo si no tiene médicos activos asignados (los dados de baja no cuentan). Queda en la base con `activo = 0` y deja de ofrecerse en la tabla de Especialidades, en el filtro de Médicos, en el alta de médico y en Programar turno; los turnos que ya la tenían conservan su nombre. No se puede crear otra especialidad con el ID o el nombre de una dada de baja (`control/gestor_especialidad.py`).
- Atender un turno crea un historial clínico y, opcionalmente, una receta con medicamentos (`control/gestor_receta.py`).

## Errores de negocio
`entities/exceptions.py`: `EntidadNoEncontradaError`, `EstadoInvalidoError`, `DuplicadoError`, `ValidacionError`.

## Usuarios
Personal administrativo de la clínica. No hay login ni roles.

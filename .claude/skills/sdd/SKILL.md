---
name: sdd
description: Usala siempre que trabajes con Spec-Driven Development en este proyecto (docs/constitution.md o cualquier archivo dentro de specs/) - redactar, revisar o cambiar specs, planes y tareas, o implementar y validar tareas de una spec.
---
# Spec-Driven Development (SDD)

## Flujo

Constitución → Spec → Clarificación → Plan → Tareas → Implementación → Validación → Cambio.

- Nunca pases a la siguiente fase sin la aprobación explícita del usuario.
- La spec manda: si algo no está en la spec, no se implementa. Si falta una decisión, pará y preguntá.
- Un cambio de requisitos se hace primero en la spec, después en el plan y las tareas, y por último en el código.
- Cada spec vive en `specs/NNN-nombre/` con `spec.md`, `plan.md` y `tasks.md`, y figura en `specs/INDEX.md`.
- Al cerrar o bloquear cada tarea o fase, actualizá `MEMORY.md` con 2-3 líneas. El detalle va a `docs/historial/`; el archivo se mantiene en ~50 líneas.

## Cómo se escribe
- Lenguaje llano. Specs, planes y comentarios solo afirman lo que el código hace (o hará, si es un requisito); lo existente se verifica en el código antes de escribirlo.
- Un término técnico solo va si figura en `docs/glosario.md`. Si hace falta uno nuevo, se suma al glosario con el archivo donde se aplica, en el mismo cambio.

## Plantilla de spec (spec.md)

```
# Spec NNN — <Nombre>
Estado: borrador | aprobada | implementada
## Contexto y objetivo
## Usuarios
## Historias de usuario
- HU-1. Como <rol>, quiero <acción> para <beneficio>.
## Definiciones (solo si hay términos que puedan interpretarse de varias formas)
## Requisitos funcionales
## Requisitos no funcionales
## Casos límite
## Fuera de alcance
## Criterios de finalización
## Dudas abiertas
- [NECESITA ACLARACIÓN] <duda>
```

La spec describe el QUÉ y el POR QUÉ. Nada de stack, arquitectura ni nombres de archivos. El usuario de la app es el **personal administrativo** de la clínica (no hay login ni roles); los **pacientes** solo reciben los recordatorios por email.

## Requisitos en EARS

- RF-x: CUANDO <evento>, EL SISTEMA <respuesta>.
- RF-x: SI <condición no deseada>, ENTONCES EL SISTEMA <respuesta>.
- RF-x: MIENTRAS <estado>, EL SISTEMA <respuesta>.
- RF-x: EL SISTEMA <comportamiento permanente>.

Cada RF tiene que ser verificable: nada de "rápido", "intuitivo" o "lindo" sin un criterio medible.

## Plan (plan.md)

Archivos y responsabilidades por capa (`entities/`, `control/`, `boundary/persistence/`, `boundary/services/`, `frontend/`) · Reglas de negocio en `entities/` y `control/`, con los estados de `docs/domain.md` · SQL solo en los DAOs · Migración en `data/sql/migrations/` si cambia el esquema · Algoritmo en pseudocódigo · Excepciones de `entities/exceptions.py` que se lanzan · Interfaz · Decisiones justificadas con su alternativa descartada · Tests con pytest. Indicá qué RF cubre cada parte.

## Tareas (tasks.md)

```
- [ ] **Tn. <Descripción>.** RF-x, RF-y
- Hecho cuando: <comprobación verificable>.
```

Máximo 20-30 min por tarea, en orden de dependencia. Si salen más de 10, proponé dividir la spec.

## Implementación

Una sola tarea por vez: primero el test que falla, después el código hasta que pase, `python -m pytest tests/ -q` en verde, marcar la tarea, actualizar `MEMORY.md` y parar. Si la tarea toca la interfaz, levantar la app y revisar la pantalla.

## Cómo testear sin base
Los `Gestor*` reciben sus DAOs por el constructor. En los tests se pasa un `MagicMock` y se configura lo que devuelve:

```python
from unittest.mock import MagicMock
turno_dao = MagicMock()
turno_dao.buscar_por_id.return_value = turno_libre
gestor = GestorTurno(turno_dao, MagicMock(), MagicMock())
```

Ver `tests/test_gestor_turno.py` como ejemplo.

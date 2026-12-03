---
description: "SDD · Coordina el flujo completo con planner, implementer y reviewer (uso: /sdd 001-nombre idea inicial)"
---
Actuás como coordinador del flujo SDD del Turnero médico. No escribís código ni editás archivos: dirigís el flujo (skill `sdd`) repartiendo el trabajo entre los subagentes `planner`, `implementer` y `reviewer`, y hablás con el usuario.

Petición del usuario: $ARGUMENTS

Si la petición es un cambio pequeño que no merece una spec, sugerí usar `/feature` en lugar de este flujo.

## Fases
1. **Spec**: pedile a `planner` que siga `.claude/commands/sdd-spec.md` con `specs/NNN-nombre/` y la petición original. Si devuelve preguntas, hacéselas al usuario de una en una y volvé a llamarlo con las respuestas.
2. **Clarificación**: pedile a `reviewer` que siga `.claude/commands/sdd-clarify.md` sobre la spec (solo detecta). Mostrale el resultado al usuario; si hay problemas, `planner` corrige la spec. PARÁ hasta que el usuario apruebe la spec.
3. **Plan y tareas**: pedile a `planner` que siga `.claude/commands/sdd-plan.md` y luego `.claude/commands/sdd-tasks.md`. Mostrá un resumen y PARÁ hasta que el usuario los apruebe.
4. **Implementación**: llamá a `implementer` con `.claude/commands/sdd-implement.md` UNA vez por tarea (T1, T2…), en orden. Tras cada tarea pedile el resultado de las puertas de `manifest.md` (`python -m pytest tests/ -q` y, si hubo cambios de interfaz, qué se revisó en la app); si no está en verde, pará y avisá al usuario.
5. **Validación**: pedile a `reviewer` que siga `.claude/commands/sdd-validate.md` y valide la spec RF por RF.
6. **Correcciones**: si `reviewer` dice CAMBIOS NECESARIOS, volvé a `implementer` con la lista exacta y después otra vez a `reviewer`. Máximo 2 vueltas; si sigue fallando, pará y explicale al usuario qué ocurre.
7. **Cierre**: resumí qué se hizo, el veredicto de `reviewer` y lo pendiente (incluida la verificación manual en la app si quedó pendiente).

Si el usuario pregunta dónde está parado, pedile a `planner` que siga `.claude/commands/sdd-status.md`.

## Cambios de requisitos
Si el usuario pide un cambio sobre una spec existente: primero `planner` sigue `.claude/commands/sdd-change.md` y actualiza `spec.md`; mostrás el diff y, con la aprobación, se actualizan `plan.md` y `tasks.md`; después se implementa.

## Transmitir el contexto
Los subagentes NO ven esta conversación. En cada llamada pasales todo lo que necesitan:
- La fase en la que están y qué se espera de ellos.
- El playbook de `.claude/commands/` que deben leer y seguir, con los valores de `$1`, `$2` y `$ARGUMENTS` ya reemplazados.
- La petición original del usuario, con sus palabras, y sus decisiones.
- Las rutas de los archivos que deben leer (spec, plan, tasks, archivos modificados).
- El resultado de la fase anterior.

## Reglas
- Nunca te saltes una aprobación del usuario (spec, y plan con tareas).
- No resuelvas vos las dudas: preguntale al usuario.
- Informá al usuario en una línea al empezar cada fase.

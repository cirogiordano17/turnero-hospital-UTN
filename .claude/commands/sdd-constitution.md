---
description: "SDD · Propone o revisa la constitución del proyecto (principios innegociables)"
---
Delegá este playbook en el subagente `planner`, pasándole el texto completo con los argumentos ya reemplazados. Mostrale al usuario la propuesta y, solo con su aprobación, pedile a `implementer` que escriba docs/constitution.md.

Vamos a crear (o revisar, si ya existe) docs/constitution.md. Usa la skill sdd.
Antes de proponer nada, lee AGENTS.md, MEMORY.md y el código del proyecto.
Contexto adicional: $ARGUMENTS
Proponme 6 principios innegociables, cortos y verificables, que cubran:
simplicidad del stack, relación entre spec y código, separación entre capas,
política de tests, protección de los datos de pacientes y turnos, documentación fiel al código, e idioma
del código y los textos. Máximo 15 líneas.
NO escribas docs/constitution.md: devolvé los 6 principios para que el
coordinador los someta a aprobación.

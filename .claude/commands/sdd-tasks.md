---
description: "SDD · Divide el plan en tareas pequeñas y verificables (uso: /sdd-tasks 001-nombre)"
---
Delegá este playbook en el subagente `planner`, pasándole el texto completo con los argumentos ya reemplazados. Después mostrale al usuario la lista de tareas.

A partir de specs/$1/spec.md y specs/$1/plan.md, genera specs/$1/tasks.md
siguiendo el formato de la skill sdd:
- Tareas pequeñas (máx. 20-30 min cada una), en orden de dependencia.
- Cada una con los RF que cubre y una línea "Hecho cuando:" verificable.
- Checkboxes.
- Intenta que no sean más de 10: si salen más, propón dividir la spec.

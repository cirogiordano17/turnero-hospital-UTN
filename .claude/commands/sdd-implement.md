---
description: "SDD · Implementa UNA tarea, tests primero (uso: /sdd-implement 001-nombre T3)"
---
Delegá este playbook en el subagente `implementer`, pasándole el texto completo con los argumentos ya reemplazados. Después mostrale al usuario el resultado.

Implementa SOLO la tarea $2 de specs/$1/tasks.md, siguiendo specs/$1/plan.md,
docs/constitution.md y la skill sdd.
1. Escribe primero los tests y comprueba que fallan.
2. Escribe el código hasta que pasen.
3. Ejecuta `python -m pytest tests/ -q` (y si tocaste la interfaz, levantá la app
y revisá la pantalla) y devuelve el resultado.
4. Marca $2 como hecha en tasks.md e indica qué RF cubre. Debajo de la tarea,
anotá la decisión principal y la alternativa descartada, con el porqué.
5. Actualiza `MEMORY.md`: 2-3 líneas en "Estado actual" y "Próximos pasos";
si la tarea queda bloqueada o con tests rojos, regístralo de inmediato.
Después PÁRATE. No empieces la siguiente tarea.

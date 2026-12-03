---
description: "SDD · Nuevo requisito: primero la spec, luego el código (uso: /sdd-change 001-nombre cambio)"
---
Delegá este playbook en el subagente `planner`, pasándole el texto completo con los argumentos ya reemplazados. Mostrale al usuario el diff de la spec y esperá su aprobación.

Nuevo requisito para la spec specs/$1/ (el texto que va después del nombre de
la carpeta): $ARGUMENTS
NO toques código. Usa la skill sdd.
1. Actualiza specs/$1/spec.md: nuevo RF (o cambio de uno existente) en EARS,
sus casos límite y lo que queda fuera de alcance.
2. Indica qué partes de plan.md y tasks.md habría que cambiar después.
3. Devolvé las secciones modificadas de la spec para que el coordinador las
muestre y espere la aprobación. No toques plan.md ni tasks.md hasta que se te
pida.

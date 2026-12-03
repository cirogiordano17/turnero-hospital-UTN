---
description: "SDD · Revisa la spec como un QA, solo detecta (uso: /sdd-clarify 001-nombre)"
---
Delegá este playbook en el subagente `reviewer`, pasándole el texto completo con los argumentos ya reemplazados. Después mostrale al usuario lo que devuelva.

Revisa specs/$1/spec.md como si fueras un QA muy profesional. Usa la skill sdd.
Devuelve una lista:
1. Ambigüedades restantes (requisitos que no se pueden verificar).
2. Contradicciones entre requisitos.
3. Casos límite no cubiertos (horarios, superposiciones, agendas, estados del turno, datos faltantes del paciente).
4. Conflictos con docs/constitution.md y docs/domain.md.
5. Afirmaciones sobre el sistema que no coinciden con el código, o términos
que no están en docs/glosario.md.
No propongas soluciones todavía: solo detecta. Formato: lista numerada.
No modifiques archivos.

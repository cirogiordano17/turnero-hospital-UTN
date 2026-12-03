---
description: "SDD · Valida la spec RF por RF (uso: /sdd-validate 001-nombre)"
---
Delegá este playbook en el subagente `reviewer`, pasándole el texto completo con los argumentos ya reemplazados. Después mostrale al usuario el veredicto.

Recorre specs/$1/spec.md requisito por requisito. Para cada RF indica qué test
lo cubre y el resultado de ejecutarlo con `python -m pytest tests/ -q`.
Los RF de interfaz que no se puedan testear, dejá los pasos exactos de
verificación manual en la app.
Revisá también que comentarios, docstrings y documentación tocados solo
afirmen lo que el código hace.
Si algún RF no está cubierto o falla, dilo claramente. NO arregles nada todavía.
Después comprueba los criterios de finalización y devuelve un veredicto:
¿la spec está cumplida?

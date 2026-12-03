---
description: "SDD · Entrevista y genera la spec (uso: /sdd-spec 001-nombre idea inicial)"
---
Delegá este playbook en el subagente `planner`, pasándole el texto completo con los argumentos ya reemplazados. Después mostrale al usuario lo que devuelva.

NO escribas código en ningún momento. Lee docs/constitution.md, docs/domain.md y MEMORY.md, y usa la skill sdd.
Carpeta de la spec: specs/$1/
Idea inicial (el texto que va después del nombre de la carpeta): $ARGUMENTS
Tu trabajo:
1. Si hay ambigüedades, devolvé una lista numerada de preguntas (máximo 5) y no
generes la spec todavía. El coordinador se las hará al usuario y volverá a
llamarte con las respuestas. Cubrí casos límite, errores y qué queda fuera de
esta versión.
2. Con las respuestas, generá specs/$1/spec.md siguiendo la plantilla de la
skill sdd, con los requisitos en EARS y "Estado: borrador". Sumala a specs/INDEX.md.
3. Solo el QUÉ y el POR QUÉ: nada de stack, arquitectura ni nombres de archivos.

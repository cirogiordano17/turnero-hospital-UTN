---
description: "SDD · Genera el plan técnico de una spec aprobada (uso: /sdd-plan 001-nombre)"
---
Delegá este playbook en el subagente `planner`, pasándole el texto completo con los argumentos ya reemplazados. Después mostrale al usuario un resumen.

Lee docs/constitution.md, docs/domain.md, docs/architecture.md, AGENTS.md y specs/$1/spec.md. Usa la skill sdd.
NO escribas código.
Genera specs/$1/plan.md con: archivos que se crean o modifican y la
responsabilidad de cada uno por capa (entities, control, boundary/persistence,
boundary/services, frontend), reglas de negocio en entities/control con la
fecha y hora actual como parámetro cuando la regla dependa de ellas, SQL solo
en los DAOs, migración nueva en data/sql/migrations/ si cambia el esquema,
algoritmo en pseudocódigo, excepciones de negocio que se lanzan, cómo se ve en
la interfaz, decisiones técnicas justificadas (con su alternativa descartada)
y estrategia de tests con pytest (`python -m pytest tests/ -q`).
Todo debe respetar la constitución y cubrir todos los RF. Marca qué RF cubre
cada parte. Si la spec no está aprobada o tiene dudas abiertas, para y avísame.

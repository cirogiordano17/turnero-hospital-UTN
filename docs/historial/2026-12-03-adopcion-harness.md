# 2026-12-03 — Adopción del flujo de trabajo con specs

- Se adoptó un flujo de trabajo basado en specs: spec → plan → tareas → tests → validación, con aprobación en cada fase. Los archivos son `AGENTS.md`, `manifest.md`, `docs/`, `specs/` y `.claude/` (agentes `planner`, `implementer`, `reviewer` y `ux-ui`, comandos `/sdd-*` y `/feature`, skills `sdd` y `git-commit`).
- Inventario inicial: Python 3.13, 54 tests de pytest en verde, app con `python -m frontend.app`.
- Principios agregados a la constitución: documentación fiel al código, repo público, historial intacto, baja en lugar de borrado.
- Deuda técnica relevada en `docs/architecture.md`.
- Decisiones tomadas por defecto (revisables): ver "Decisiones" en `MEMORY.md`.

# MEMORY.md — Turnero médico

## Estado actual
- 2026-12-03: adoptado el flujo con specs (`AGENTS.md`, `manifest.md`, constitución, dominio, arquitectura, glosario, ADR-001, agentes, comandos y skills). Detalle en `docs/historial/2026-12-03-adopcion-harness.md`.
- Tests: 54/54 en verde (`python -m pytest tests/ -q`).
- `data/sql/create.sql` e `inserts.sql` existen pero el `.gitignore` los ignora (`*.sql`): un clon nuevo no puede crear la base.

## Decisiones
- `AGENTS.md` es la fuente de reglas; `CLAUDE.md` solo lo importa.
- Tomadas por defecto el 2026-12-03, revisables:
  - Frontend: rediseño de escritorio con CustomTkinter (no web), después de la limpieza. Lleva ADR.
  - Roles: recepción (programa/cancela turnos, ABM de pacientes y médicos) y médico (su agenda, atención, recetas). Si el login aplica también al escritorio se define en la spec de la API.
  - Baja lógica en lugar de borrado (constitución, punto 9).
  - Consultas con LLM: solo lectura en la primera versión.
  - Datos de ejemplo: se reemplazan laboratorios reales y emails que no sean ficticios.

## Próximos pasos (backlog, en orden)
1. `/feature` script de la base: dejar de ignorar `*.sql`, comparar `create.sql` con la base local (incluida la migración de contactos), datos ficticios.
2. `/feature` sacar el código viejo (`models/`, `gestores/`, `main.py`): verificar que nada lo use y dejar un solo punto de entrada.
3. `/sdd` rediseño del frontend con CustomTkinter (sanatorio moderno). Agente `ux-ui` para la auditoría.
4. `/sdd` API REST sobre los gestores con autenticación y roles (ADR por dependencias).
5. `/sdd` consultas en lenguaje natural con la API de Claude: sin SQL generado, operaciones cerradas, sin datos personales al modelo, defensa contra prompt injection con tests.
6. (opcional) `/sdd` rendimiento MySQL: índices medidos con EXPLAIN, evaluar pool de conexiones.
- Al cerrar todo: sección "Cómo trabajé" en el README.
- Una tarea por sesión; ninguna se cierra con tests en rojo.

## Errores a evitar
- Importar desde `models/` o `gestores/` (código viejo) en lugar de `entities/` y `control/`.
- Escribir SQL fuera de `boundary/persistence/`.
- Escribir rutas locales o datos personales en archivos versionados.

# MEMORY.md — Turnero médico

## Estado actual
- 2026-12-03: adoptado el flujo con specs (`AGENTS.md`, `manifest.md`, constitución, dominio, arquitectura, glosario, ADR-001, agentes, comandos y skills). Detalle en `docs/historial/2026-12-03-adopcion-harness.md`.
- 2026-12-03 `/feature` script de la base hecho y commiteado: `create.sql` e `inserts.sql` ahora en git, esquema completo (incluye `contactos_paciente`), datos ficticios con contactos `@example.com`, `SET NAMES utf8mb4`, `compose.yaml` (`turnero-mysql`, crea la base sola) y `tests/test_esquema.py`. Verificado desde cero en el puerto 3307: 15 tablas, 3 vistas, acentos bien, la app abre. Tests 56/56. Detalle en `docs/historial/2026-12-03-script-base.md`.
- 2026-12-03 `/feature` código viejo: borrados `models/`, `gestores/` y `main.py` (38 archivos; último commit que los tiene: `789e704`). Antes se comprobó que los 67 módulos vivos importan con esos paquetes bloqueados. Nuevo `tests/test_imports.py` (un test por módulo). Tests 128/128, la app abre. Detalle en `docs/historial/2026-12-03-codigo-viejo.md`.
- El contenedor viejo `hospital_db` del usuario sigue con sus datos; pasar a `turnero-mysql` es opcional (mismo puerto: uno a la vez).

## Decisiones
- `AGENTS.md` es la fuente de reglas; `CLAUDE.md` solo lo importa.
- Tomadas por defecto el 2026-12-03, revisables:
  - Frontend: rediseño de escritorio con CustomTkinter (no web), después de la limpieza. Lleva ADR.
  - Roles: recepción (programa/cancela turnos, ABM de pacientes y médicos) y médico (su agenda, atención, recetas). Si el login aplica también al escritorio se define en la spec de la API.
  - Baja lógica en lugar de borrado (constitución, punto 9).
  - Consultas con LLM: solo lectura en la primera versión.
  - Datos de ejemplo: se reemplazan laboratorios reales y emails que no sean ficticios.

## Próximos pasos (backlog, en orden)
1. ~~Script de la base~~ hecho y commiteado.
2. ~~Código viejo~~ hecho.
   - Pendiente chico (`/feature`): `turnos_pacientes.json`/`.csv` y `__init__.py` de la raíz; `data/database.py` → conexión de `boundary/` (deuda 8); `reports/` sin uso (deuda 9).
3. `/sdd` rediseño del frontend con CustomTkinter (sanatorio moderno). Agente `ux-ui` para la auditoría.
4. `/sdd` API REST sobre los gestores con autenticación y roles (ADR por dependencias).
5. `/sdd` consultas en lenguaje natural con la API de Claude: sin SQL generado, operaciones cerradas, sin datos personales al modelo, defensa contra prompt injection con tests.
6. (opcional) `/sdd` rendimiento MySQL: índices medidos con EXPLAIN, evaluar pool de conexiones.
- Al cerrar todo: sección "Cómo trabajé" en el README y sección "Integrantes" (pedir al usuario los nombres como deben figurar).
- Una tarea por sesión; ninguna se cierra con tests en rojo.

## Errores a evitar
- Escribir SQL fuera de `boundary/persistence/`.
- Escribir rutas locales o datos personales en archivos versionados.
- Correr un `.sql` sin `SET NAMES utf8mb4`: los acentos quedan como "GonzÃ¡lez".
- `data/database.py` ignora `.env` (puerto y contraseña fijos): las pantallas que lo usan van a otra base si cambia `DB_PORT`.

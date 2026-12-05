# AGENTS.md — Turnero médico

Aplicación de escritorio para gestionar los turnos de una clínica: médicos, pacientes, especialidades, agendas, turnos, atención con historial clínico y recetas en PDF, recordatorios por email y reportes con gráficos. Trabajo práctico grupal de la UTN-FRC.

## Stack y estructura
- Python 3.13 + Tkinter con ttkbootstrap 2.2.7 (tema "clinica_serena", también el selector de fecha), MySQL 8 en Docker, `mysql-connector-python` sin ORM, reportlab (PDF), matplotlib (gráficos), smtplib (email), pytest.
- Sin dependencias nuevas sin un ADR que las justifique (`docs/decisions/`).
- Capas (Entity-Control-Boundary):
  - `entities/`: clases del dominio y sus estados. Sin SQL, sin Tkinter, sin `print`.
  - `control/`: casos de uso (`Gestor*`). Reciben los DAOs por el constructor. Sin SQL ni Tkinter.
  - `boundary/persistence/`: todo el SQL (un DAO por tabla) y la conexión (`database.py`).
  - `boundary/services/`: email y PDF.
  - `frontend/`: ventanas Tkinter. Los `controllers/` solo pasan pedidos a `control/`.
- Detalle de la estructura y deuda técnica conocida: `docs/architecture.md`.

## Convenciones
- Código, interfaz y documentación en español (así está el código existente).
- Nombres descriptivos, funciones cortas.
- Comentarios y docstrings: dicen qué hace el código y por qué, en lenguaje simple. Un nombre de patrón o principio solo aparece si el código lo implementa de verdad y figura en `docs/glosario.md`.
- Errores de negocio con las excepciones de `entities/exceptions.py`, no devolviendo `True`/`False`.
- Interfaz: las medidas en píxeles que le hacen lugar al texto (ancho de columna, alto de fila, tamaño de ventanas) pasan por `escalar()` de `frontend/styles/theme.py`, para que crezcan con la escala de Windows (ADR-003).

## Dominio
- Entidades, estados del turno y reglas: `docs/domain.md`.
- Un turno cambia de estado solo a través de los métodos de `Turno`; una transición inválida lanza `EstadoInvalidoError`.

## Datos
- `data/sql/create.sql` es siempre el esquema completo y actual; `data/sql/inserts.sql`, los datos de ejemplo (ficticios, emails `@example.com`). Un cambio de esquema actualiza `create.sql` y, además, agrega `data/sql/migrations/NNN_descripcion.sql` con el `ALTER` para bases que ya existen.
- Los scripts SQL empiezan con `SET NAMES utf8mb4;` (sin eso los acentos se guardan mal).
- `tests/test_esquema.py` falla si un DAO usa una tabla que `create.sql` no crea.
- Credenciales solo en `.env` (ignorado por git); `.env.example` lleva valores de ejemplo.

## Documentación
- El README, las specs, los ADR y los comentarios solo afirman lo que el código hace y se puede señalar en un archivo. Nada de funcionalidades, números o patrones que no estén en el código.
- Cada término técnico que se use en la documentación figura en `docs/glosario.md` con el archivo donde se aplica.

## Forma de trabajar
- Hacé solo lo que se pide: no agregues funcionalidades por tu cuenta.
- Antes de tocar código, leé `docs/constitution.md`, `docs/domain.md` y la spec activa (`specs/NNN-*/`).
- Funcionalidad nueva por el flujo SDD (`/sdd`); cambio chico por `/feature`.
- Cambios pequeños y enfocados; no reescribas lo que funciona.
- Al terminar, resumí qué cambiaste y, por cada decisión, qué se eligió, qué alternativa se descartó y por qué (2-3 líneas).

## Límites
- ✅ Siempre: actualizar `MEMORY.md` al cerrar o bloquear cada tarea o fase.
- ⚠️ Preguntá antes: crear archivos nuevos, borrar archivos, cambiar el esquema de la base o agregar dependencias.
- ⚠️ Preguntá antes: cualquier cambio que borre datos (ver constitución, punto 9).
- 🚫 Nunca: subir `.env`, credenciales, rutas locales o datos personales (el repo es público); reescribir la historia de git ni quitar créditos del grupo.

## Commits
- Solo cuando el usuario lo pide o aprueba el cierre de una funcionalidad, con la skill `git-commit`.
- Antes de commitear, resumí qué incluye.
- Conventional commits en español (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:`).

## Verificación
- `python -m pytest tests/ -q`: los tests de `entities/` y `control/` no usan base (los DAOs se reemplazan con objetos falsos).
- Cambios de interfaz: levantar la app (`python -m frontend.app`, con `hospital_db` corriendo) y revisar la pantalla. Si no se pudo abrir, decirlo; no darlo por verificado.
- Detalle y puertas de calidad: `manifest.md`.

## Memoria
- Al empezar, leé `MEMORY.md`.
- Al cerrar o bloquear cada tarea o fase, actualizalo: estado y próximo paso en 2-3 líneas. El detalle va a `docs/historial/`.
- Máximo ~50 líneas. Lo que se vuelve regla permanente pasa a este archivo o a un ADR.

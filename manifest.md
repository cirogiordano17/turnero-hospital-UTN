# Manifiesto — Turnero médico

Fuente de verdad operativa: stack, comandos y puertas de calidad. Los principios están en `docs/constitution.md` y las decisiones en `docs/decisions/`.

## Identidad
- Proyecto: turnero médico de escritorio (repo `turnero-hospital-UTN`, rama `main`).
- Usuario de la aplicación: el personal administrativo de la clínica (no hay login ni roles).

## Stack
| Componente | Tecnología | Versión |
| --- | --- | --- |
| Lenguaje | Python | 3.13 |
| Interfaz | Tkinter + ttkbootstrap (tema propio "clinica_serena", ADR-002) | ttkbootstrap 2.2.7 |
| Selector de fecha (hasta la tarea T9 de la spec 001) | tkcalendar | — |
| Base de datos | MySQL en Docker | 8 |
| Acceso a datos | mysql-connector-python (DAOs propios, sin ORM) | — |
| PDF | reportlab | — |
| Gráficos | matplotlib | — |
| Email | smtplib (Gmail SMTP) | stdlib |
| Configuración | python-dotenv | — |
| Tests | pytest + `unittest.mock` | — |

Las versiones exactas de las librerías no están fijadas: no hay `requirements.txt` todavía.

## Comandos
| Acción | Comando |
| --- | --- |
| Levantar MySQL con la base cargada | `docker compose up -d` (contenedor `turnero-mysql`) |
| Borrar la base y empezar de cero | `docker compose down -v` |
| Turnos libres a futuro | `python data/generar_turnos.py` |
| Correr la app | `$env:PYTHONIOENCODING = "utf-8"; python -m frontend.app` |
| Tests | `python -m pytest tests/ -q` |

## Puertos y datos
- MySQL: `127.0.0.1:${DB_PORT}` (3306 por defecto), base `hospital_db`, contenedor `turnero-mysql` de `compose.yaml` (con `--lower_case_table_names=1`). Volumen `turnero_mysql_data`.
- Si ya existe otro MySQL en 3306, cambiar `DB_PORT` en `.env` o correr uno a la vez.
- Variables de entorno: `.env` (ver `.env.example`).

## Puertas de calidad
1. `python -m pytest tests/ -q` en verde; ninguna tarea se cierra con tests rojos.
2. Si cambió la interfaz de escritorio: la app abre con `python -m frontend.app`, se recorre la pantalla tocada y la terminal no muestra tracebacks.
3. Cuando exista la API: se levanta, se prueban en `/docs` los endpoints tocados (sin token, con token y con cada rol) y pasan sus tests.
4. Sin `.env`, credenciales, rutas locales ni datos personales en el commit.
5. La documentación tocada solo afirma lo que el código hace (ver `docs/constitution.md`).
6. La spec y el plan aprobados cubren lo implementado.
7. Cada tarea deja escrita la decisión principal y la alternativa descartada.

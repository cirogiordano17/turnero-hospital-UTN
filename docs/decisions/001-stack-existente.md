# ADR-001 — Stack existente: Python + Tkinter + MySQL

Estado: aceptado (2026-12-03)

## Contexto
El proyecto nació como trabajo práctico de la UTN-FRC. La cátedra pedía una aplicación de escritorio en Python con base de datos relacional.

## Decisión
Se mantiene el stack actual: Python 3.13, Tkinter con sv-ttk, MySQL 8 en Docker con `mysql-connector-python` y SQL escrito a mano en DAOs, reportlab, matplotlib, smtplib y pytest.

## Alternativas descartadas
- Pasar a una app web: cambia el alcance del trabajo y no es el objetivo actual (dejar presentable lo que hay).
- Usar un ORM (SQLAlchemy): sumaría una dependencia y ocultaría el SQL, que es parte de lo que el proyecto muestra.

## Consecuencias
- Toda dependencia nueva necesita su ADR.
- Falta fijar las versiones en un `requirements.txt` (deuda en `docs/architecture.md`).

# 2026-12-03 — `/feature` sacar el código viejo

## Qué se encontró
- `models/` y `gestores/` eran la versión anterior a la separación en capas (`entities/`, `control/`, `boundary/`). Solo los importaba `main.py`, un script de ejemplo de consola que no importaba nadie.
- Con `models`, `gestores` y `main` bloqueados, los 67 módulos de `entities/`, `control/`, `boundary/`, `frontend/` y `reports/` importaban sin errores.
- `models/laboratorio.py`, `medicamento.py` y `enums.py` no tenían equivalente en `entities/`, pero tampoco tenían uso.

## Qué se hizo
- `git rm` de `models/`, `gestores/` y `main.py` (38 archivos). Punto de entrada único: `python -m frontend.app`.
- `tests/test_imports.py`: importa cada módulo de la app; falla si alguno apunta a código que ya no existe. Se comprobó con un archivo temporal que importaba `models.turno`: el test falló como se esperaba.

## Decisión
- Elegido: borrar y registrar el último commit que tiene el código (`789e704`). Para recuperar un archivo: `git show 789e704:models/medicamento.py`.
- Descartado: moverlo a una carpeta `legacy/`. Seguirían dos versiones del sistema a la vista y se podrían volver a importar; git ya guarda la historia.
- Los commits de los integrantes que escribieron ese código quedan en el historial.

## Verificación
- `python -m pytest tests/ -q`: 128/128 (56 anteriores + 72 de imports).
- `python -m frontend.app`: abre y queda 8 s sin errores en la terminal.

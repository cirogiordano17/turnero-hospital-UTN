# 2026-12-03 — `/feature` limpieza chica

## Qué se encontró
- `turnos_pacientes.json` y `.csv` eran archivos de prueba de los reportes (una lista vacía y una línea de encabezados). Ningún código los genera ni los lee.
- `__init__.py` de la raíz: vacío, nadie importaba el proyecto como paquete.
- `data/database.py` tenía `127.0.0.1`, `3306`, `root` y `1234` escritos en la clase, y además 13 llamadas en 6 pantallas y una en `data/generar_turnos.py` pasaban `"127.0.0.1:3306/hospital_db"`, que pisaba host y puerto.
- `boundary/persistence/database.py` usa una sola conexión compartida que también usa el hilo de recordatorios (cada 5 minutos).

## Qué se hizo
- `git rm` de `turnos_pacientes.json`, `turnos_pacientes.csv` y `__init__.py`.
- Nueva función `config_db()` en `boundary/persistence/database.py`: lee `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD` y `DB_NAME`. La usan las dos clases de conexión. Contraseña por defecto `1234` (decisión del usuario).
- `data/database.py`: usa `config_db()`; `conectar()` ya no recibe texto de conexión; se quitó `obtener_instancia` (sin uso).
- Llamadas a `db.conectar()` sin argumento en las 6 pantallas y en `generar_turnos.py`.
- `tests/test_config_db.py`: 4 tests (variables de entorno, valores por defecto, la clase vieja usa la misma configuración, ningún `host:puerto` escrito en el código). Con el código anterior fallaban 2.

## Decisión
- Elegido: una sola fuente de configuración (`config_db()`) y que la clase vieja siga abriendo su propia conexión.
- Descartado: pasar esas pantallas a la conexión compartida de `boundary/`. El hilo de recordatorios usa esa misma conexión y una pantalla podría cerrarla en medio de una consulta. La conexión vieja se elimina cuando las pantallas pasen por `control/` (deuda 2); compartir conexiones entre hilos se evalúa con el pool (backlog, ítem 6).

## Verificación
- `python -m pytest tests/ -q` y `pytest tests/ -q`: 132/132 (sacar el `__init__.py` de la raíz no cambió nada).
- Con `DB_PORT=3307` contra `turnero-mysql`: `EspecialidadesController().listar()` y la clase vieja leen esa base. Sin variables, leen la base local del puerto 3306.
- `python -m frontend.app`: abre y queda 8 s sin errores en la terminal.

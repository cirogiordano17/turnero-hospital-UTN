# 2026-12-03 — `/feature` script de la base

## Qué se encontró
- `data/sql/create.sql` e `inserts.sql` existían pero no estaban en git: el `.gitignore` ignoraba `*.sql` y la excepción apuntaba a nombres de archivo que no existían.
- El esquema de `create.sql` + `migrations/ampliacion_bd_contactos.sql` coincidía con la base local (columnas, claves foráneas, índices y vistas comparados en una base de prueba).
- `create.sql` solo no creaba `contactos_paciente`, y esa tabla quedaba vacía: los recordatorios fallan sin contacto.
- Datos no ficticios: 4 laboratorios reales y un email `@gmail.com`.
- Al cargar los scripts en un MySQL nuevo, los acentos se guardaban con doble codificación.

## Qué se hizo
- `.gitignore`: se sacaron `*.sql` y las excepciones rotas.
- `create.sql`: suma `contactos_paciente` y un aviso de que borra la base. La migración de contactos se borró (quedó incorporada).
- `inserts.sql`: laboratorios inventados, emails `@example.com` (dominio reservado, no entrega a nadie) y un contacto de email por paciente.
- Ambos scripts empiezan con `SET NAMES utf8mb4;`.
- `compose.yaml`: MySQL 8 (`turnero-mysql`) que ejecuta los dos scripts la primera vez. Contraseña desde `.env`.
- `tests/test_esquema.py`: falla si un DAO usa una tabla que `create.sql` no crea. Con el esquema anterior habría detectado `contactos_paciente`.
- README: sección de instalación de la base.

## Decisión
- Elegido: `create.sql` como esquema completo + `compose.yaml` para crear la base con un comando.
- Descartado: esquema base + migraciones en orden. Obliga a quien instala a saber qué correr y en qué orden; así quedó afuera la tabla de contactos. Las migraciones quedan solo para cambiar bases que ya tienen datos.

## Verificación
- `docker compose up -d` desde cero (puerto 3307, contraseña de prueba): 15 tablas, 3 vistas, 10 contactos, acentos correctos leídos desde la app.
- `python -m frontend.app` contra esa base: abre y queda 8 s sin errores en la terminal. No se recorrieron las pestañas a mano.
- `python -m pytest tests/ -q`: 56/56.

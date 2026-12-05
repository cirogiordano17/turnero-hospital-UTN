# Glosario

Términos técnicos que aparecen en la documentación o en el código, con el lugar exacto donde se aplican. Si un término no está acá, no va en el README ni en las specs.

| Término | Qué es, en simple | Dónde está en este proyecto |
| --- | --- | --- |
| ECB (Entity-Control-Boundary) | Separar el código en tres grupos: lo que el sistema sabe (Entity), los casos de uso (Control) y lo que habla con el exterior (Boundary). | Carpetas `entities/`, `control/`, `boundary/` + `frontend/` |
| Patrón State | En lugar de un `if estado == ...` por todos lados, cada estado es una clase que sabe a qué estados puede pasar. | `entities/states/`, usado por `entities/turno.py` |
| DAO (Data Access Object) | Clase que junta todo el SQL de una tabla, para que el resto del código no escriba SQL. | `boundary/persistence/*_dao.py` |
| Singleton | Una clase de la que existe una sola instancia en toda la app. | `boundary/persistence/database.py` (`Database`) |
| Inyección de dependencias | Un objeto recibe lo que necesita (por ejemplo, sus DAOs) desde afuera, por el constructor, en vez de crearlo él. | Constructores de `control/gestor_*.py` |
| Mock | Objeto falso que reemplaza a uno real en un test y registra cómo se lo llamó. | `tests/test_gestor_*.py` (`MagicMock`) |
| Excepción de dominio | Error con nombre propio para un problema de negocio, en vez de devolver `False`. | `entities/exceptions.py` |
| Context manager | Objeto que se usa con `with` y se encarga de abrir y cerrar algo solo. | `Database.__enter__`/`__exit__` en `database.py` |
| Contraste mínimo AA (WCAG 2.1) | Relación de luminosidad entre un texto y su fondo, con la fórmula de las pautas de accesibilidad WCAG 2.1. El nivel AA pide al menos 4,5:1 para texto común y 3:1 para indicadores como el borde de foco. | `frontend/styles/paleta.py` (`contraste()`, `PARES_TEXTO_FONDO`, `PARES_FOCO`), comprobado en `tests/test_paleta.py` |
| Foco (de teclado) | El elemento que recibe las teclas; con Tab pasa al siguiente. Se marca con un borde o un punteado para que se vea cuál es. | `frontend/styles/theme.py` (colores del indicador en botones, campos y tablas) y `frontend/main_window.py` (solo la sección visible recibe el foco) |
| Transacción | Un grupo de cambios en la base que se guardan todos juntos o ninguno: si uno falla, se deshacen los anteriores. | `Database.ejecutar_en_transaccion` en `boundary/persistence/database.py`, usada por `TurnoDAO.cambiar_estado_con_registro` (estado del turno y su fila en `cambio_estado`) |
| Migración (de base de datos) | Script que cambia la estructura de una base que ya existe, sin perder sus datos, para dejarla igual que `create.sql`. | `data/sql/migrations/001_especialidad_activo.sql` |
| Baja lógica | En lugar de borrar un registro, se lo marca como inactivo (`activo = 0`) y deja de mostrarse; sigue en la base para los datos que lo nombran. | `dar_de_baja` de `boundary/persistence/paciente_dao.py`, `medico_dao.py` y `especialidad_dao.py` |
| Escala de pantalla (alta resolución) | Ajuste de Windows que agranda texto y ventanas (por ejemplo, 150 %) en pantallas con muchos píxeles. La app la maneja ella misma para verse nítida: la letra crece sola y las medidas en píxeles se multiplican por la escala. | `run_app` (`high_dpi=True`) en `frontend/main_window.py` y `escalar()` en `frontend/styles/theme.py` (ADR-003) |

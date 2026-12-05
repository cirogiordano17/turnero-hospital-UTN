# Constitución del proyecto

Principios innegociables. Toda spec, plan y tarea debe cumplirlos. Si algo acá choca con un pedido, se para y se pregunta antes de seguir.

1. **La spec manda.** Nada se implementa si no está en la spec activa o en un `/feature` aprobado. Si falta una decisión, se pregunta en lugar de suponer.

2. **Cada capa en su lugar.** El SQL vive solo en `boundary/persistence/`; las reglas de negocio, en `entities/` y `control/`; la interfaz solo muestra y delega en `control/`. Una pantalla nueva no consulta la base directamente.

3. **Tests como puerta.** Ninguna tarea se cierra con tests en rojo. El comportamiento nuevo o modificado de `entities/` y `control/` trae su test con pytest, sin base de datos.

4. **La documentación dice la verdad.** README, specs, ADR y comentarios solo afirman lo que el código hace y se puede señalar en un archivo. Cada término técnico usado figura en `docs/glosario.md`. Si algo no se puede señalar en el código, se saca o se implementa.

5. **Simple antes que vistoso.** Se prefiere el código que se entiende al leerlo. Un patrón o una dependencia nueva se justifica con un problema concreto del proyecto (ADR), no por cómo queda en el README.

6. **Las decisiones quedan escritas.** Cada decisión técnica relevante se registra con su porqué y la alternativa descartada; la que afecta a más de una funcionalidad, como ADR en `docs/decisions/`.

7. **Repo público.** Todo lo que se versiona tiene que poder leerlo alguien de afuera: sin rutas locales, datos personales ni credenciales. Los datos de ejemplo son ficticios.

8. **Historial y créditos intactos.** El proyecto es grupal: no se reescribe la historia de git ni se quitan créditos de los integrantes.

9. **Los datos no se borran, se dan de baja.** Pacientes, médicos, especialidades, turnos, historiales y recetas se desactivan (`activo = 0`) o cambian de estado; no se eliminan. El código actual todavía borra en cascada (deuda 4 en `docs/architecture.md`): no se suma código nuevo que borre.

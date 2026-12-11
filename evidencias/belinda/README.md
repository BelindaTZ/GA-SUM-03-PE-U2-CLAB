# Evidencias de implementación e integración

**Responsable:** Belinda Betzabeth Toaquiza Zambrano.

## Entorno de ejecución

- Usuario de Windows: Usuario.
- Usuario de Git: BelindaTZ.
- Equipo: DESKTOP-OCH81AB.
- Fechas de ejecución: 9 y 10 de diciembre de 2026.
- Entorno: Windows, PowerShell, Docker Desktop y Postman.
- Sistema: CLAB — Reservas y Agenda.

## Inventario de evidencias

| Archivo | Descripción |
| --- | --- |
| [01-despliegue-microservicio.png](01-despliegue-microservicio.png) | Despliegue Docker Compose y verificación de salud. |
| [02-validacion-autenticacion-jwt.png](02-validacion-autenticacion-jwt.png) | Rechazo de solicitudes sin JWT y aceptación de tokens válidos. |
| [03-creacion-reserva-postgresql.png](03-creacion-reserva-postgresql.png) | Creación de una reserva mediante POST y respuesta HTTP 201. |
| [04-consulta-y-listado.png](04-consulta-y-listado.png) | Consulta individual y listado paginado mediante GET. |
| [05-conflictos-y-autorizacion.png](05-conflictos-y-autorizacion.png) | Detección de solapamiento, restricción de consultas y cancelaciones ajenas. |
| [06-cancelacion-reserva.png](06-cancelacion-reserva.png) | Cancelación autorizada y rechazo de cancelación repetida. |
| [07-persistencia-postgresql.png](07-persistencia-postgresql.png) | Migraciones Flyway exitosas y almacenamiento de la reserva cancelada. |
| [08a-postman-collection-runner.png](08a-postman-collection-runner.png) | Primera parte de la ejecución automatizada de Postman. |
| [08b-postman-collection-runner.png](08b-postman-collection-runner.png) | Segunda parte de la misma ejecución automatizada. |
| [09-postman-validacion-endpoint.png](09-postman-validacion-endpoint.png) | Consulta individual de una reserva cancelada y cuatro comprobaciones aprobadas. |

## Resultados de validación

- 43 pruebas automatizadas mediante Maven, JUnit, H2 y MockMvc.
- 10 casos HTTP de integración sobre Docker, Nginx y PostgreSQL.
- 32 comprobaciones automáticas aprobadas mediante Collection Runner.
- 4 comprobaciones adicionales en una consulta individual de Postman.
- 2 migraciones Flyway aplicadas correctamente.

Las capturas 08a y 08b corresponden a una misma ejecución del Collection Runner, presentada en dos imágenes debido a la extensión de los resultados.

Las evidencias corresponden a ejecuciones reales en el equipo de la responsable. No se incluyen contraseñas, secretos JWT ni tokens de acceso.
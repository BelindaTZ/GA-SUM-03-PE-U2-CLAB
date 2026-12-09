# Microservicio de Reservas y Agenda

**Responsable de implementación:** Belinda Betzabeth Toaquiza Zambrano.

## Responsabilidad

Gestionar la creación, consulta y cancelación de reservas de laboratorios conforme al contrato OpenAPI de CLAB.

## Base tecnológica

| Componente | Tecnología |
| --- | --- |
| Lenguaje | Java 25 |
| Framework | Spring Boot 3.5.16 |
| Construcción | Maven Wrapper 3.9.12 |
| Persistencia | Spring Data JPA |
| Base de datos | PostgreSQL |
| Pruebas locales | H2 y JUnit |
| Autenticación prevista | JWT |
| Monitoreo | Spring Boot Actuator |

## Estructura

- `pom.xml`: dependencias y configuración de construcción del microservicio.
- `src/main/java/`: código fuente Java.
- `src/main/resources/`: configuración de la aplicación.
- `src/test/java/`: pruebas automatizadas.
- `src/test/resources/`: configuración del entorno de pruebas.

## Configuración de integración

El servicio utiliza el puerto interno 8082 y la ruta `/health` de Actuator.

| Variable | Descripción | Valor predeterminado |
| --- | --- | --- |
| `RESERVAS_PORT` | Puerto de la aplicación | `8082` |
| `SERVER_ADDRESS` | Dirección de escucha | `0.0.0.0` |
| `RESERVAS_DB_URL` | URL JDBC de PostgreSQL | Requerido |
| `RESERVAS_DB_USER` | Usuario de la base de datos | Requerido |
| `RESERVAS_DB_PASSWORD` | Contraseña de la base de datos | Requerido |
| `CLAB_JWT_SECRET_BASE64` | Secreto para validación JWT | Requerido |

Los valores sensibles se proporcionan mediante variables de entorno y no se almacenan en el código fuente.

## Compilación

Desde la raíz del repositorio:

```powershell
.\mvnw.cmd clean verify
```

Artefacto generado:

`src/servicio-reservas/target/servicio-reservas-0.0.1-SNAPSHOT.jar`

## Contrato API

La especificación de referencia se encuentra en [openapi.yaml](../../docs/api/openapi.yaml).

Operaciones previstas:

| Método | Ruta | Funcionalidad |
| --- | --- | --- |
| POST | `/api/v1/reservas` | Crear reserva |
| GET | `/api/v1/reservas/{id}` | Consultar reserva |
| PATCH | `/api/v1/reservas/{id}` | Cancelar reserva |

## Estado de implementación

La configuración base del proyecto se encuentra disponible y se ha verificado su compilación mediante Maven.

Quedan pendientes la implementación de las operaciones de negocio, la persistencia definitiva, la validación JWT y la comprobación del estado de salud sobre PostgreSQL.

## Coordinación de infraestructura

- Juliana Emanuel Pino: Dockerfile, optimización de imágenes y healthcheck.
- Humberto Herrera Barco: Docker Compose, PostgreSQL y variables de entorno.
- Nixon Piguave Montaño: balanceo de carga y escalado horizontal.
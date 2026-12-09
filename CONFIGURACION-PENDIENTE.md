# Coordinación de la configuración técnica

## Base tecnológica

| Elemento | Configuración |
| --- | --- |
| Microservicio | Reservas y Agenda |
| Módulo Maven | `src/servicio-reservas` |
| Java | 25 |
| Spring Boot | 3.5.16 |
| Maven Wrapper | 3.9.12 |
| Persistencia | Spring Data JPA y PostgreSQL |
| Puerto interno | 8082 |
| Endpoint de salud | `/health` |
| Artefacto | `servicio-reservas-0.0.1-SNAPSHOT.jar` |

El proyecto Maven contiene un único módulo ejecutable:
Reservas y Agenda, sobre el cual se desarrollarán
los experimentos B1, B2 y B3.

## Configuración de la aplicación

Las siguientes variables son consumidas por
`src/servicio-reservas/src/main/resources/application.properties`.

| Variable | Descripción | Valor predeterminado |
| --- | --- | --- |
| `RESERVAS_PORT` | Puerto interno | `8082` |
| `SERVER_ADDRESS` | Dirección de escucha | `0.0.0.0` |
| `RESERVAS_DB_URL` | URL JDBC de PostgreSQL | Sin valor |
| `RESERVAS_DB_USER` | Usuario de PostgreSQL | Sin valor |
| `RESERVAS_DB_PASSWORD` | Contraseña de PostgreSQL | Sin valor |
| `CLAB_JWT_SECRET_BASE64` | Secreto previsto para JWT | Sin valor |

Los valores sensibles se establecerán mediante `.env`,
sin incorporarlos al historial del repositorio.

## Responsabilidades de integración

### Belinda Toaquiza Zambrano

- [x] Configuración Maven y Maven Wrapper.
- [x] Estructura Java y configuración de la aplicación.
- [x] Compilación y verificación inicial mediante Maven.
- [x] Incorporación del contrato OpenAPI y artefactos Postman.
- [x] Configuración inicial de seguridad.
- [ ] Implementación de endpoints, persistencia y JWT.
- [ ] Definición e inicialización del esquema de PostgreSQL.
- [ ] Validación funcional del API.

### Juliana Emanuel Pino

- [ ] Dockerfile multietapa y Dockerfile de etapa única.
- [ ] Exclusiones del contexto de construcción.
- [ ] Healthcheck mediante `/health`.
- [ ] Adaptación y ejecución del experimento B1.

El contexto de construcción debe considerar el `pom.xml`
principal, Maven Wrapper y el módulo de Reservas.

Para la prueba de reconstrucción con caché, utilizar
un archivo Java existente, como `ReservasApplication.java`.

El perfil `e2` del PFC no es necesario en la configuración
actual del microservicio.

### Humberto Herrera Barco

- [ ] Docker Compose y `.env.example`.
- [ ] PostgreSQL, redes y volúmenes persistentes.
- [ ] Portainer y políticas de reinicio.
- [ ] Verificación integrada del estado de salud.
- [ ] Ejecución del experimento B2.

### Nixon Piguave Montaño

- [ ] Configuración del balanceador.
- [ ] Integración con Docker Compose.
- [ ] Configuración de una y tres réplicas.
- [ ] Ejecución del experimento B3.

El balanceador deberá dirigir las solicitudes al puerto
interno del microservicio. El endpoint previsto para
las pruebas de lectura es `GET /api/v1/reservas/{id}`.

## Estado de la integración

La base Java ha superado la compilación y verificación
inicial con Maven. Las pruebas locales utilizan H2.

La configuración definitiva de PostgreSQL, la
autenticación JWT y los endpoints de negocio se
incorporarán en los siguientes incrementos.

Las mediciones experimentales deberán realizarse
sobre una versión integrada, funcional y estable.
# Microservicio de Reservas y Agenda

**Responsable de implementación:** Belinda Betzabeth Toaquiza Zambrano.

## Responsabilidad

Gestionar la creación, consulta individual, listado paginado y cancelación de reservas de laboratorios conforme al contrato OpenAPI de CLAB.

## Base tecnológica

| Componente | Tecnología |
| --- | --- |
| Lenguaje | Java 25 |
| Framework | Spring Boot 3.5.16 |
| Construcción | Maven Wrapper 3.9.12 |
| Persistencia | Spring Data JPA |
| Base de datos | PostgreSQL |
| Migraciones | Flyway |
| Pruebas automatizadas | H2, JUnit y MockMvc |
| Autenticación | JWT mediante Spring Security |
| Monitoreo | Spring Boot Actuator |

## Estructura

- `pom.xml`: dependencias y configuración de construcción.
- `src/main/java/`: código fuente Java.
  - `controller/`: exposición de operaciones REST.
  - `dto/`: solicitudes y respuestas del API.
  - `exception/`: manejo centralizado de errores.
  - `model/`: entidades y estados del dominio.
  - `repository/`: consultas y persistencia JPA.
  - `service/`: reglas de negocio y transacciones.
  - `security/`: configuración de validación JWT.
- `src/main/resources/`: configuración y migraciones SQL.
- `src/test/java/`: pruebas automatizadas.
- `src/test/resources/`: configuración del entorno de pruebas.

## Configuración de integración

El servicio utiliza el puerto interno 8082 y la ruta pública `/health` de Actuator.

| Variable | Descripción | Valor predeterminado |
| --- | --- | --- |
| `RESERVAS_PORT` | Puerto de la aplicación | `8082` |
| `SERVER_ADDRESS` | Dirección de escucha | `0.0.0.0` |
| `RESERVAS_DB_URL` | URL JDBC de PostgreSQL | Requerido |
| `RESERVAS_DB_USER` | Usuario de la base de datos | Requerido |
| `RESERVAS_DB_PASSWORD` | Contraseña de la base de datos | Requerido |
| `CLAB_JWT_SECRET_BASE64` | Secreto para validación JWT | Requerido |

Los valores sensibles se proporcionan mediante variables de entorno y no se almacenan en el código fuente.

## Compilación y pruebas

Desde la raíz del repositorio:

```powershell
.\mvnw.cmd clean verify
```

Artefacto generado:

`src/servicio-reservas/target/servicio-reservas-0.0.1-SNAPSHOT.jar`

La implementación cuenta con 43 pruebas automatizadas:

| Clase | Pruebas |
| --- | ---: |
| ReservasApplicationTest | 3 |
| PersistenciaTest | 7 |
| ReservaServiceTest | 15 |
| ReservaApiTest | 18 |
| Total | 43 |

Las pruebas verifican la persistencia, las reglas de negocio, las operaciones HTTP y la autenticación mediante tokens JWT firmados.

## Contrato API

La especificación de referencia se encuentra en [openapi.yaml](../../docs/api/openapi.yaml).

| Método | Ruta | Funcionalidad | Respuesta exitosa |
| --- | --- | --- | --- |
| POST | `/api/v1/reservas` | Crear reserva | 201 |
| GET | `/api/v1/reservas` | Listar reservas paginadas | 200 |
| GET | `/api/v1/reservas/{id}` | Consultar reserva | 200 |
| PATCH | `/api/v1/reservas/{id}` | Cancelar reserva | 200 |
| GET | `/health` | Consultar estado de salud | 200 |

Las cuatro operaciones de reservas requieren autenticación JWT. El endpoint de salud es público.

## Reglas de negocio

- El identificador del usuario se obtiene del JWT autenticado.
- El laboratorio solicitado debe existir.
- La hora de fin debe ser posterior a la hora de inicio.
- No se permiten reservas activas solapadas ni horarios bloqueados.
- Las consultas se restringen a las reservas propias.
- Únicamente el propietario puede cancelar una reserva pendiente o confirmada.
- La cancelación conserva el registro y libera el intervalo horario.
- La paginación comienza en 1 y admite hasta 100 elementos por página.
- Las reservas se ordenan por identificador descendente.
- Las fechas de cancelación se registran en UTC.

Se utilizan transacciones, bloqueo pesimista del laboratorio y control de versión optimista de las reservas. Estos mecanismos están destinados a preservar la consistencia durante operaciones concurrentes.

## Autenticación JWT

| Parámetro | Valor |
| --- | --- |
| Algoritmo | HS256 |
| Emisor | `clab-identidad-lab` |
| Audiencia | `clab-reservas` |
| Identificador de usuario | Claim `sub` numérico positivo |
| Expiración | Claim `exp` obligatorio |
| Secreto | Base64, mínimo 32 bytes decodificados |

El entorno experimental utiliza un generador local de tokens, sin implementar un servidor de identidad independiente.

### Preparación del entorno

Desde la raíz del repositorio, si todavía no existe `.env`:

```powershell
Copy-Item .env.example .env
```

Completar las credenciales locales de PostgreSQL y generar un secreto JWT:

```powershell
[Convert]::ToBase64String(
    [System.Security.Cryptography.RandomNumberGenerator]::GetBytes(32)
)
```

Asignar el resultado a `CLAB_JWT_SECRET_BASE64` en `.env`.

Cada integrante utiliza sus propias credenciales. No publicar el archivo `.env`, los secretos ni los tokens generados.

Si existe un volumen PostgreSQL previamente inicializado, conservar las credenciales correspondientes.

### Generación de tokens

```powershell
$token = .\scripts\generar-token.ps1 -IdUsuario 42 -Minutos 120
$headers = @{ Authorization = "Bearer $token" }
```

El script se encuentra en [scripts/generar-token.ps1](../../scripts/generar-token.ps1).

Los tokens deben generarse exclusivamente para el entorno experimental.

## Despliegue mediante Docker Compose

```powershell
docker compose --env-file .env -f docker-compose.yml -f docker-compose.scale.yml config --quiet

docker compose --env-file .env -f docker-compose.yml -f docker-compose.scale.yml up --build --wait --scale reservas=1
```

Verificar el estado de salud:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8080/health"
```

## Datos de prueba para los experimentos

Flyway inicializa un catálogo sintético con los laboratorios 1, 2 y 3.

Para crear una reserva de prueba:

```powershell
$baseUrl = "http://127.0.0.1:8080/api/v1"

$token = .\scripts\generar-token.ps1 -IdUsuario 42 -Minutos 120
$headers = @{ Authorization = "Bearer $token" }

$body = @{
    idLaboratorio = 3
    fechaReserva = (Get-Date).AddDays(1).ToString("yyyy-MM-dd")
    horaInicio = "09:00"
    horaFin = "11:00"
    motivo = "Reserva para experimentos"
} | ConvertTo-Json

$reserva = Invoke-RestMethod `
    -Uri "$baseUrl/reservas" `
    -Method Post `
    -Headers $headers `
    -ContentType "application/json" `
    -Body $body

$idReserva = $reserva.idReserva
```

Consultar la reserva:

```powershell
Invoke-RestMethod `
    -Uri "$baseUrl/reservas/$idReserva" `
    -Headers $headers
```

Para B2 y B3 se debe utilizar el identificador real obtenido durante la creación, un JWT vigente del propietario y el mismo conjunto de datos durante las mediciones comparables.

Si el horario ya está ocupado, seleccionar otro intervalo disponible.

## Validación de integración

El 9 de diciembre de 2026 se verificaron:

- 43 pruebas automatizadas exitosas, sin fallos, errores ni omisiones.
- Despliegue con PostgreSQL, Reservas, Nginx y Portainer.
- Aplicación exitosa de las dos migraciones Flyway.
- Diez comprobaciones HTTP mediante el microservicio contenerizado.
- Autenticación y autorización mediante JWT.
- Conservación del registro de reserva cancelada en PostgreSQL.

Las capturas se encuentran en [evidencias/belinda](../../evidencias/belinda/).

Estas comprobaciones funcionales no sustituyen las mediciones oficiales de rendimiento, escalabilidad y recuperación de los experimentos B1, B2 y B3.

## Alcance y limitaciones

La implementación adapta el microservicio de Reservas al entorno experimental de la unidad 2.

Se utiliza un catálogo local de laboratorios y un mecanismo experimental de emisión de JWT. No se despliegan servicios independientes de Identidad y Laboratorios.

La operación de disponibilidad incluida en el contrato OpenAPI queda fuera del alcance de esta implementación.

## Coordinación de infraestructura

- Juliana Emanuel Pino: Dockerfile, optimización de imágenes y healthcheck.
- Humberto Herrera Barco: Docker Compose, PostgreSQL y variables de entorno.
- Nixon Piguave Montaño: balanceo de carga y escalado horizontal.
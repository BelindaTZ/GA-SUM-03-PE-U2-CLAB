# Contrato API REST — Reservas y Agenda

**Responsable:** Belinda Betzabeth Toaquiza Zambrano.

## Procedencia de los artefactos

La especificación OpenAPI y los artefactos iniciales de Postman proceden del taller de diseño del API REST de CLAB:

- Repositorio: [GA-TL-04-FORM-Taller](https://github.com/JulianaEmanuel/GA-TL-04-FORM-Taller).
- Revisión de referencia: [`3e6e62f`](https://github.com/JulianaEmanuel/GA-TL-04-FORM-Taller/tree/3e6e62f21adbffcb3fd55c0410f59504d12ffd98).
- Incorporación al repositorio experimental: [`266e999`](https://github.com/BelindaTZ/GA-SUM-03-PE-U2-CLAB/commit/266e999).

Se conserva el contrato OpenAPI original como referencia de diseño y trazabilidad. La colección Postman se adapta a las operaciones efectivamente implementadas y al despliegue contenerizado de la práctica experimental.

## Archivos

| Archivo | Descripción |
| --- | --- |
| `openapi.yaml` | Especificación OpenAPI 3.0.3 original del microservicio. |
| `clab.postman_collection.json` | Colección adaptada con ocho solicitudes y pruebas automatizadas. |
| `clab.postman_environment.json` | Configuración de variables para el entorno Docker local, sin credenciales. |

## Operaciones implementadas

| Método | Ruta | Esquema de respuesta | HTTP |
| --- | --- | --- | --- |
| POST | `/api/v1/reservas` | Reserva | 201 |
| GET | `/api/v1/reservas` | PaginaReservas | 200 |
| GET | `/api/v1/reservas/{id}` | Reserva | 200 |
| PATCH | `/api/v1/reservas/{id}` | ReservaCancelada | 200 |

Se implementaron cuatro operaciones, superando el mínimo de tres establecido en la guía de la práctica.

La consulta de disponibilidad permanece documentada en el contrato original, pero no forma parte del alcance ejecutable de esta práctica.

## Adaptaciones de Postman

La colección original contenía cinco operaciones con ejemplos estáticos de solicitudes y respuestas. Para la práctica experimental se realizaron los siguientes cambios:

- Configuración del acceso mediante Nginx en el puerto local 8080.
- Selección de las cuatro operaciones implementadas.
- Sustitución de ejemplos estáticos por comprobaciones automatizadas.
- Captura dinámica del identificador de la reserva creada.
- Incorporación de una fecha de reserva configurable.
- Incorporación de dos usuarios de prueba mediante JWT independientes.
- Validación automática de códigos HTTP, estructuras JSON y reglas de negocio.
- Incorporación de pruebas negativas de autenticación, autorización, solapamiento y estado de reserva.
- Cancelación de la reserva creada al finalizar la ejecución.

Los artefactos originales permanecen disponibles en el historial de Git.

## Preparación del entorno

Desde la raíz del repositorio, configurar `.env` siguiendo las instrucciones del [microservicio](../../src/servicio-reservas/README.md).

Iniciar Docker Desktop y ejecutar:

```powershell
docker compose --env-file .env -f docker-compose.yml -f docker-compose.scale.yml up --build --wait --scale reservas=1
```

Comprobar el estado de salud:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8080/health"
```

## Configuración de Postman

Importar los archivos de colección y entorno:

- `clab.postman_collection.json`
- `clab.postman_environment.json`

Seleccionar el entorno `CLAB - Docker Local`.

| Variable | Descripción |
| --- | --- |
| `baseUrl` | `http://127.0.0.1:8080`, sin el prefijo `/api/v1`. |
| `token` | JWT local correspondiente al usuario 42. |
| `tokenOtroUsuario` | JWT local correspondiente al usuario 50. |
| `fechaReserva` | Fecha de prueba en formato YYYY-MM-DD. Si está vacía, se genera para el día siguiente. |
| `reservaId` | Variable de colección obtenida automáticamente después del POST exitoso. |

Generar los tokens desde PowerShell:

```powershell
.\scripts\generar-token.ps1 -IdUsuario 42 -Minutos 120 |
    Set-Clipboard
```

Pegar el valor en la variable local `token`.

```powershell
.\scripts\generar-token.ps1 -IdUsuario 50 -Minutos 120 |
    Set-Clipboard
```

Pegar el valor en la variable local `tokenOtroUsuario`.

No publicar los tokens, las credenciales ni el archivo `.env`. No exportar el entorno con los valores secretos incorporados.

## Ejecución automatizada

Seleccionar `Run collection` y configurar una iteración, sin retrasos, ejecutando las ocho solicitudes en su orden original.

| Caso | Solicitud | HTTP esperado | Comprobaciones |
| --- | --- | ---: | ---: |
| 01 | Acceso sin token | 401 | 4 |
| 02 | Crear reserva | 201 | 4 |
| 03 | Listar reservas | 200 | 4 |
| 04 | Consultar reserva por ID | 200 | 4 |
| 05 | Crear reserva solapada | 409 | 4 |
| 06 | Cancelar reserva ajena | 403 | 4 |
| 07 | Cancelar reserva propia | 200 | 4 |
| 08 | Repetir cancelación | 409 | 4 |
| Total | 8 solicitudes | | 32 |

Cada solicitud verifica el código HTTP, el formato JSON, el esquema de respuesta y una condición específica de negocio.

Si una ejecución incompleta deja una reserva activa, se debe cancelar dicha reserva o seleccionar otra fecha disponible antes de repetir la colección.

## Resultados obtenidos

La colección se ejecutó el 10 de diciembre de 2026 sobre el despliegue local con Docker Compose, Nginx y PostgreSQL.

| Indicador | Resultado |
| --- | ---: |
| Iteraciones | 1 |
| Solicitudes ejecutadas | 8 |
| Comprobaciones aprobadas | 32 |
| Comprobaciones fallidas | 0 |
| Comprobaciones omitidas | 0 |
| Errores | 0 |
| Duración total | 2,329 s |
| Tiempo medio de respuesta | 158 ms |

Adicionalmente, se realizó una consulta individual de la reserva cancelada, mediante una copia temporal de la solicitud GET adaptada al estado CANCELADA. Se obtuvo HTTP 200 y cuatro comprobaciones aprobadas.

Los tiempos registrados corresponden a una ejecución funcional de Postman y no constituyen mediciones oficiales de rendimiento o escalabilidad.

## Evidencias

- [Collection Runner — primera parte](../../evidencias/belinda/08a-postman-collection-runner.png).
- [Collection Runner — segunda parte](../../evidencias/belinda/08b-postman-collection-runner.png).
- [Validación individual del endpoint](../../evidencias/belinda/09-postman-validacion-endpoint.png).

## Alcance de la validación

Las pruebas verifican los casos funcionales seleccionados y las estructuras JSON correspondientes. No constituyen una comprobación exhaustiva de todas las respuestas posibles del contrato OpenAPI.

La relación con la arquitectura original del PFC y las adaptaciones experimentales se documentan en el informe técnico.
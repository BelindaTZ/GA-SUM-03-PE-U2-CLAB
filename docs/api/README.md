# Contrato API REST — Reservas y Agenda

**Responsable:** Belinda Betzabeth Toaquiza Zambrano.

## Archivos

| Archivo | Descripción |
| --- | --- |
| `openapi.yaml` | Especificación OpenAPI 3.0.3 del microservicio. |
| `clab.postman_collection.json` | Colección de solicitudes y ejemplos del API REST. |
| `clab.postman_environment.json` | Variables de entorno para las pruebas en Postman. |

## Operaciones seleccionadas

| Método | Ruta | Funcionalidad |
| --- | --- | --- |
| POST | `/api/v1/reservas` | Crear una reserva. |
| GET | `/api/v1/reservas/{id}` | Consultar una reserva. |
| PATCH | `/api/v1/reservas/{id}` | Cancelar una reserva. |

La implementación deberá respetar las rutas, los esquemas, los códigos de estado HTTP y el formato de errores establecidos en el contrato.

## Configuración de Postman

Importar la colección y el archivo de entorno en Postman.

Las variables utilizadas son:

- `baseUrl`: dirección de acceso al sistema desplegado, sin el prefijo `/api/v1`.
- `token`: JWT válido para las solicitudes protegidas.

Los tokens y las credenciales reales no deben almacenarse en los archivos versionados.

## Estado actual

El contrato OpenAPI y los artefactos Postman se encuentran incorporados como referencia para la implementación.

La actualización de las solicitudes y las pruebas automatizadas se realizará una vez que las operaciones del microservicio estén implementadas y disponibles en el entorno contenerizado.
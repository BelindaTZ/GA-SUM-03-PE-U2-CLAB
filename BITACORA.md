# Bitácora del equipo

Responsables: todos. Añadir una entrada por sesión real, sin inventar fechas, asistencia ni resultados.

## Plantilla de registro (duplicar por sesión)
- Fecha y hora:
- Integrantes presentes:
- Actividades realizadas:
- Problemas encontrados y solución:
- Evidencias o commits relacionados:
- Próximo paso:

## Sesión 0 — Inicialización y organización del repositorio

- Fecha y hora: 07/12/2026, 21:30 23:01.
- Integrantes presentes: Belinda Toaquiza Zambrano.
- Actividades realizadas:
  - Creación e inicialización del repositorio público destinado a la práctica experimental de la Unidad 2.
  - Organización de la estructura de directorios de acuerdo con los entregables solicitados en la guía de la actividad.
  - Preparación del reparto de responsabilidades entre los cuatro integrantes del equipo.
  - Creación de los directorios destinados al código fuente, infraestructura, experimentos, datos crudos, análisis y evidencias.
  - Preparación de la estructura inicial del informe LaTeX, incluyendo la carátula, las secciones requeridas por la rúbrica y las bibliografías individuales.
  - Incorporación de plantillas para los aportes individuales y las declaraciones de uso de inteligencia artificial.
  - Creación del README principal, la bitácora del equipo y el documento temporal de coordinación técnica.
  - Incorporación de reglas iniciales de exclusión mediante `.gitignore`.
  - Publicación de la estructura base para permitir el desarrollo paralelo de los integrantes.
- Problemas encontrados y solución:
  - No se dispone de un registro contemporáneo de incidencias durante esta sesión.
- Evidencias o commits relacionados:
  - [Commit inicial del repositorio](https://github.com/BelindaTZ/GA-SUM-03-PE-U2-CLAB/commit/49feb6f975373dee085bd63603c52794652a30f4).
  - [Reparto de responsabilidades](REPARTO.md).
  - [Estructura del informe](docs/main.tex).
  - [README del proyecto](README.md).
  - Commit: `49feb6f` — Add files via upload.
- Próximo paso: recuperar los antecedentes del PFC, integrar la implementación del microservicio y desarrollar los experimentos según las responsabilidades asignadas.

## Sesión 1 — Preparación del experimento B3
- Fecha y hora: 08/12/2026, registro a las 00:24 
- Integrantes presentes: Nixon Piguave Montaño.
- Actividades realizadas:
  - Definición de la hipótesis y el protocolo B3: una y tres réplicas, tres repeticiones por escenario, 500 solicitudes y 20 clientes concurrentes por ejecución.
  - Preparación del script de carga con JWT, CSV por solicitud, cálculo de métricas y hashes SHA-256.
  - Verificación del script con siete pruebas locales aprobadas; todavía no se realizaron mediciones del sistema CLAB.
  - Incorporación de hipótesis y protocolo al informe, ajuste de presentación de la tabla existente y actualización de `docs/main.pdf` mediante la secuencia `pdflatex → biber → pdflatex → pdflatex`.
- Problemas encontrados y solución: sin problemas en esta etapa.
- Evidencias o commits relacionados:
  - [Script de carga](experimentos/b3/carga.py), [instrucciones y protocolo](experimentos/b3/README.md) y [pruebas automáticas](experimentos/b3/tests/test_carga.py).
  - [Hipótesis B3](docs/secciones/02-hipotesis-b3.tex) y [protocolo B3 del informe](docs/secciones/05-protocolo-b3.tex).
  - [Informe completo recompilado](docs/main.pdf).
- Próximo paso: integrar el balanceador con el Compose real y comprobar el funcionamiento con una y tres réplicas antes de ejecutar B3.

## Sesión 2 — Base del Compose e hipótesis B2
- Fecha y hora: 08/12/2026, 16:55 – 17:35
- Integrantes presentes: Humberto Herrera Barco.
- Actividades realizadas:
  - Revisión del `docker-compose.yml`, `.env.example` y del endpoint `/health` de Reservas del PFC E2 (commit `ac37b8b`) como base del Compose de la práctica.
  - Preparación local de un borrador del Compose: política `unless-stopped`, Portainer 2.45.4 y healthcheck con 3 reintentos. No se sube hasta integrar el código de Reservas y el Dockerfile.
  - Redacción de la hipótesis B2 antes de medir.
- Problemas encontrados y solución: el Compose no puede probarse todavía porque `src/` aún no contiene el código importado; se coordina con Belinda y Juliana.
- Evidencias o commits relacionados: [Hipótesis B2](docs/secciones/02-hipotesis-b2.tex).
- Próximo paso: integrar el Compose con el código de Reservas y el Dockerfile, levantar el sistema y preparar el script de B2.

## Sesión 3 — Configuración de la base técnica del microservicio

- Fecha y hora: 08/12/2026, 18:20 - 19:40.
- Integrantes presentes: Belinda Toaquiza Zambrano.
- Actividades realizadas:
  - Revisión de la base tecnológica del PFC E2.
  - Configuración del proyecto Maven con Java 25 y Spring Boot 3.5.16.
  - Reutilización de Maven Wrapper 3.9.12.
  - Creación de la estructura inicial del microservicio de Reservas y Agenda.
  - Configuración de las dependencias de persistencia, seguridad y monitoreo.
  - Configuración de las propiedades de la aplicación mediante variables de entorno.
  - Implementación de la configuración inicial de seguridad para permitir el acceso al endpoint de salud y restringir las demás rutas.
  - Ejecución de pruebas automatizadas con H2 y compilación exitosa mediante Maven.
- Problemas encontrados y solución:
  - Se verificó la compatibilidad de las versiones de Java y Maven con el proyecto.
  - Se configuró el acceso sin autenticación al endpoint `/health` para facilitar la posterior integración con la infraestructura de contenedores.
- Evidencias o commits relacionados:
  - [Configuración Maven](pom.xml).
  - [Código fuente y pruebas](src/servicio-reservas/src/).
  - Commit: `Configurar base Maven y seguridad inicial de Reservas`.
- Próximo paso: incorporar el contrato OpenAPI y los artefactos Postman de referencia.

## Sesión 4 — Incorporación del contrato API REST

- Fecha y hora: 08/12/2026, 19:40 - 20:20.
- Integrantes presentes: Belinda Toaquiza Zambrano.
- Actividades realizadas:
  - Recuperación de la especificación OpenAPI y los artefactos Postman desarrollados previamente para CLAB.
  - Incorporación del contrato API, la colección de solicitudes y el entorno de Postman al repositorio.
  - Identificación de las tres operaciones principales: creación, consulta y cancelación de reservas.
  - Revisión de las rutas, esquemas, códigos de estado HTTP y requisitos de autenticación establecidos en el contrato.
  - Actualización de la documentación del directorio API y de las indicaciones para las pruebas posteriores.
- Problemas encontrados y solución:
  - Se identificaron diferencias entre las operaciones del código de E2 y el contrato OpenAPI. Se estableció este último como referencia para la implementación de los endpoints.
- Evidencias o commits relacionados:
  - [Especificación OpenAPI](docs/api/openapi.yaml).
  - [Colección Postman](docs/api/clab.postman_collection.json).
  - [Entorno Postman](docs/api/clab.postman_environment.json).
  - [Documentación del API](docs/api/README.md).
  - Commit: `Incorporar contrato OpenAPI y artefactos Postman de CLAB`.
- Próximo paso: actualizar la documentación general y consolidar la estructura del repositorio para la integración del microservicio.

## Sesión 5 — Preparación del análisis B3
- Fecha y hora: 08/12/2026, registro a las 20:59.
- Integrantes presentes: Nixon Piguave Montaño.
- Actividades realizadas:
  - Preparación del analizador B3 con validación de hashes, seis ejecuciones completas y condiciones comparables.
  - Generación automática de tablas, cuatro figuras y contraste de la hipótesis desde los CSV originales.
  - Verificación con trece pruebas aprobadas y comprobación de compatibilidad con el generador de carga mediante un servidor local de prueba; sin mediciones del sistema CLAB.
  - Comprobación en mi equipo: trece pruebas aprobadas, con usuario, nombre del equipo y fecha/hora visibles en la captura.
  - Incorporación de un artículo de IEEE Access de 2022 sobre rendimiento y escalabilidad, con DOI y metadatos verificados, citado en el protocolo B3.
  - Actualización del protocolo, preparación de la incorporación de resultados al informe y recompilación de `docs/main.pdf`.
- Problemas encontrados y solución: sin problemas en esta etapa.
- Evidencias o commits relacionados:
  - [Analizador e instrucciones](analysis/b3/README.md) y [pruebas automáticas](analysis/b3/tests/test_analizar.py).
  - [Captura de las trece pruebas aprobadas en mi equipo](evidencias/nixon/pruebas-analisis-b3.png).
  - [Protocolo B3](docs/secciones/05-protocolo-b3.tex), [sección de resultados](docs/secciones/06-b3.tex) e [informe recompilado](docs/main.pdf).
- Próximo paso: integrar el balanceador, ejecutar las seis mediciones de B3 y guardar los CSV y las capturas propias de la ejecución.

## Sesión 6 — Actualización documental y organización del repositorio

- Fecha y hora: 08/12/2026, 20:20 - 21:00.
- Integrantes presentes: Belinda Toaquiza Zambrano.
- Actividades realizadas:
  - Actualización del README principal con la base tecnológica, el alcance experimental, la procedencia de los artefactos reutilizados y las instrucciones de compilación.
  - Documentación de la estructura, configuración y variables de entorno del microservicio de Reservas y Agenda.
  - Actualización del reparto de responsabilidades y de las condiciones técnicas de integración.
  - Eliminación de directorios innecesarios y revisión de referencias en los archivos del repositorio.
  - Redacción del contexto de la práctica experimental y actualización de los datos identificativos de la carátula del informe.
  - Revisión de la coherencia entre la estructura del repositorio, la implementación inicial y las actividades asignadas al equipo.
- Problemas encontrados y solución:
  - Se identificaron instrucciones de la plantilla inicial que no correspondían a la estructura actual del proyecto. Se actualizaron los documentos y se eliminaron los directorios innecesarios.
- Evidencias o commits relacionados:
  - [README principal](README.md).
  - [Reparto de responsabilidades](REPARTO.md).
  - [Configuración de integración (versión histórica)](https://github.com/BelindaTZ/GA-SUM-03-PE-U2-CLAB/blob/fcc202e1c2ef886104781d5a58203c7b6f24f55d/CONFIGURACION-PENDIENTE.md).  
  - [Documentación del microservicio](src/servicio-reservas/README.md).
  - [Contexto del informe](docs/secciones/01-contexto.tex).
  - [Documento principal LaTeX](docs/main.tex).
  - Commit: `Actualizar documentacion y estructura del entorno experimental`.
- Próximo paso: implementar las operaciones REST de Reservas y Agenda, la persistencia en PostgreSQL, la autenticación JWT y las pruebas funcionales.

## Sesión 7 — Integración del Compose y prueba piloto de B2
- Fecha y hora: 09/12/2026, 19:06 – 21:40
- Integrantes presentes: Humberto Herrera Barco.
- Actividades realizadas:
  - Adaptación del Compose a la base actual de Reservas: `db-reservas` con volumen persistente, `reservas` y Portainer 2.45.4, con redes separadas, arranque condicionado a la base saludable y política `unless-stopped`. Se incorporó `.env.example`.
  - Levantamiento con `docker compose up --build --wait`; los tres contenedores quedaron en ejecución y la base y Reservas en `healthy`. Capturas en `evidencias/humberto/`.
  - Prueba piloto del escenario 2 de B2: `kill -KILL` sobre el proceso Java con `init: true`; Docker reinició Reservas (contador de reinicios 1) y volvió a `healthy`. No forma parte de las mediciones.
  - Redacción del protocolo B2.
- Problemas encontrados y solución:
  - Reservas tarda unos 44 s en arrancar y el healthcheck lo marcaba `unhealthy` antes de terminar; se amplió `start_period` a 90 s.
  - Portainer rechazó la creación del administrador con un token de setup vencido; se reinició y se usó el token del arranque actual.
  - El PID de Java varía entre arranques (7 u 8) y `State.ExitCode` vuelve a 0 tras el reinicio; el script de B2 identificará el PID en cada repetición y leerá el código de salida del evento `die` de `docker events`.
- Evidencias o commits relacionados: [docker-compose.yml](docker-compose.yml), [.env.example](.env.example), [capturas](evidencias/humberto/), [protocolo B2](docs/secciones/05-protocolo-b2.tex).
- Próximo paso: preparar el script de B2, ejecutar las cinco repeticiones cuando Reservas tenga sus endpoints y generar los CSV.

## Sesión 8 — Implementación del modelo de dominio y persistencia

- Fecha y hora: 09/12/2026, 19:15 - 21:38.
- Integrantes presentes: Belinda Toaquiza Zambrano.
- Actividades realizadas:
  - Revisión del estado actualizado del repositorio y de la infraestructura incorporada por los integrantes del equipo.
  - Ampliación del alcance de implementación a cuatro operaciones del contrato OpenAPI: creación, listado paginado, consulta individual y cancelación de reservas.
  - Implementación de las entidades Reserva, Laboratorio y BloqueoHorario, junto con la enumeración de estados de reserva.
  - Implementación de repositorios Spring Data JPA para la consulta, persistencia, detección de solapamientos y bloqueos horarios vigentes.
  - Incorporación de mecanismos de bloqueo pesimista y optimista para el control de concurrencia.
  - Definición del esquema PostgreSQL con restricciones de integridad, claves foráneas e índices.
  - Incorporación de Flyway para administrar las migraciones del esquema y la inicialización del catálogo sintético de laboratorios.
  - Separación de las configuraciones de persistencia para PostgreSQL y H2.
  - Implementación y ejecución de pruebas automatizadas de persistencia.
- Problemas encontrados y solución:
  - Se identificó el riesgo de inicialización concurrente del esquema durante el despliegue con múltiples réplicas. Se incorporó Flyway como mecanismo de administración y coordinación de migraciones.
  - Se presentó un error de compilación debido a la ubicación incorrecta de PersistenciaTest.java. Se trasladó el archivo al directorio de pruebas y se verificó nuevamente la construcción exitosa del proyecto.
- Evidencias o commits relacionados:
  - [Modelo de dominio](src/servicio-reservas/src/main/java/com/clab/reservas/model/).
  - [Repositorios JPA](src/servicio-reservas/src/main/java/com/clab/reservas/repository/).
  - [Migraciones de base de datos](src/servicio-reservas/src/main/resources/db/migration/).
  - [Pruebas de persistencia](src/servicio-reservas/src/test/java/com/clab/reservas/repository/PersistenciaTest.java).
  - Commit: `Implementar modelo de dominio y persistencia de Reservas`.
- Próximo paso: implementar los DTO, la lógica de negocio, las validaciones, el manejo de errores y las cuatro operaciones REST seleccionadas.

## Sesión 9 — Configuración y comprobación preliminar del balanceador B3
- Fecha y hora: 09/12/2026, 21:35 – 22:15
- Integrantes presentes: Nixon Piguave Montaño.
- Actividades realizadas:
  - Configuración de Nginx y del override de Compose para escalar Reservas sin fijar direcciones por réplica, incorporación del reenvío de `Authorization` y de la cabecera `X-B3-Upstream`.
  - Redacción de la relación entre transparencia, balanceo, escalado y disponibilidad en el informe.
  - Comprobación preliminar con una réplica: los servicios quedaron saludables y las 30 solicitudes a `/health` llegaron al único backend.
  - Comprobación preliminar con tres réplicas: los servicios quedaron saludables y las 90 solicitudes a `/health` se distribuyeron en partes iguales, 30 por backend.
- Evidencias relacionadas: [inicio de Compose](evidencias/nixon/01-arranque-compose-una-replica.png), [servicios saludables](evidencias/nixon/02-servicios-saludables-una-replica.png), [30 solicitudes con una réplica](evidencias/nixon/03-distribucion-30-solicitudes-una-replica.png), [registros de Nginx](evidencias/nixon/04-registros-nginx-una-replica.png), [90 solicitudes con tres réplicas](evidencias/nixon/05-distribucion-90-solicitudes-tres-replicas.png).
- Base de la comprobación preliminar: revisión `57ca82c`, el paquete se integró posteriormente sobre el HEAD `478b6d1`, que incorpora el modelo y la persistencia recientes del equipo.
- Próximo paso: ejecutar las mediciones oficiales de B3 con el GET protegido por JWT cuando esté integrado.

## Sesión 10 — Implementación del API REST y reglas de negocio

- Fecha y hora: 09/12/2026, 21:38 - 22:30.
- Integrantes presentes: Belinda Toaquiza Zambrano.
- Actividades realizadas:
  - Implementación de los DTO de creación, cancelación, consulta y listado paginado de reservas conforme al contrato OpenAPI.
  - Incorporación de restricciones de validación para los datos de entrada y rechazo de propiedades JSON desconocidas.
  - Implementación de excepciones de negocio y manejo centralizado de errores HTTP con identificadores de correlación.
  - Ampliación del repositorio JPA para consultar y paginar las reservas correspondientes al usuario autenticado.
  - Implementación de la lógica de negocio para crear, listar, consultar y cancelar reservas.
  - Aplicación de transacciones y mecanismos de bloqueo para controlar la creación concurrente de reservas.
  - Implementación del control de propiedad de las reservas, detección de conflictos horarios y registro de cancelaciones.
  - Implementación del controlador REST con cuatro operaciones del contrato OpenAPI.
  - Incorporación de 15 pruebas automatizadas de lógica de negocio utilizando los repositorios reales y H2.
  - Verificación exitosa del proyecto mediante Maven: 25 pruebas ejecutadas, sin fallos, errores ni omisiones.
- Problemas encontrados y solución:
  - El contrato no establece completamente las reglas de visibilidad para las operaciones de consulta. Se adoptó una política de acceso restringido a las reservas propias del usuario autenticado.
  - Se centralizó el tratamiento de excepciones para mantener una estructura uniforme de errores conforme al contrato OpenAPI.
- Evidencias o commits relacionados:
  - [DTO del API](src/servicio-reservas/src/main/java/com/clab/reservas/dto/).
  - [Manejo de excepciones](src/servicio-reservas/src/main/java/com/clab/reservas/exception/).
  - [Servicio de reservas](src/servicio-reservas/src/main/java/com/clab/reservas/service/ReservaService.java).
  - [Controlador REST](src/servicio-reservas/src/main/java/com/clab/reservas/controller/ReservaController.java).
  - [Pruebas de lógica de negocio](src/servicio-reservas/src/test/java/com/clab/reservas/service/ReservaServiceTest.java).
  - Commit: `Implementar API REST y reglas de negocio de Reservas`.
- Próximo paso: implementar la autenticación JWT, verificar las respuestas HTTP mediante pruebas automatizadas y comprobar la integración con PostgreSQL y Docker Compose.

## Sesión 11 — Autenticación JWT e integración funcional del microservicio

- Fecha y hora: 09/12/2026, 22:34 - 23:20.
- Integrantes presentes: Belinda Toaquiza Zambrano.
- Actividades realizadas:
  - Revisión del estado actualizado del repositorio y de la configuración del balanceador Nginx.
  - Implementación del decodificador JWT mediante HS256 y validación de firma, emisor, audiencia, expiración e identificador de usuario.
  - Configuración de Spring Security para proteger las cuatro operaciones REST y normalizar las respuestas de autenticación y autorización.
  - Incorporación de 18 pruebas HTTP automatizadas utilizando tokens JWT firmados.
  - Ejecución exitosa de 43 pruebas automatizadas, sin fallos, errores ni omisiones.
  - Implementación de un script PowerShell para generar tokens de prueba utilizando el secreto local.
  - Configuración del entorno local mediante variables de entorno excluidas del control de versiones.
  - Construcción y despliegue del microservicio mediante Docker Compose, PostgreSQL y Nginx.
  - Verificación de diez casos funcionales HTTP, incluyendo creación, consulta, listado, cancelación, autenticación y autorización.
  - Comprobación de las migraciones Flyway y del almacenamiento de la reserva cancelada en PostgreSQL.
  - Recopilación de siete evidencias de integración funcional.
  - Actualización del README técnico con instrucciones de despliegue, autenticación y preparación de datos para los experimentos.
- Problemas encontrados y solución:
  - Los comandos whoami y hostname no estaban disponibles en la terminal utilizada. Se emplearon las variables de entorno de Windows para identificar al usuario y al equipo en las evidencias.
- Evidencias o commits relacionados:
  - [Configuración JWT](src/servicio-reservas/src/main/java/com/clab/reservas/security/JwtConfig.java).
  - [Configuración de seguridad](src/servicio-reservas/src/main/java/com/clab/reservas/SecurityConfig.java).
  - [Pruebas HTTP y JWT](src/servicio-reservas/src/test/java/com/clab/reservas/controller/ReservaApiTest.java).
  - [Generador de tokens](scripts/generar-token.ps1).
  - [Evidencias de integración](evidencias/belinda/).
  - [Documentación técnica](src/servicio-reservas/README.md).
  - Commit: `Integrar autenticacion JWT y validar microservicio contenerizado`.
- Próximo paso: completar la validación mediante Postman, documentar la implementación en el informe técnico y consolidar los aportes individuales.

## Sesión 12 — Mediciones y análisis del experimento B3
- Fecha y hora: 10/12/2026, 01:40 – 01:52 
- Integrantes presentes: Nixon Piguave Montaño.
- Actividades realizadas:
  - Ejecución alternada de las seis condiciones B3, con 500 solicitudes medidas, 20 solicitudes de calentamiento y hasta 20 clientes concurrentes por ejecución, usando el mismo GET protegido, reserva y JWT.
  - Las seis ejecuciones terminaron completas con cero errores; las tres instancias recibieron solicitudes en cada escenario de tres réplicas.
  - Validación de las seis ejecuciones y sus hashes; generación de tablas, figuras y contraste de la hipótesis desde los CSV originales.
  - Redacción de la discusión y conclusión con los resultados observados y sus límites.
- Entorno y revisión: Windows 11 Pro, Intel Core i7-8700, Docker Desktop 29.9.3 con 12 CPU lógicas y 7.71 GiB asignados, Compose 5.7.0, commit medido `c9efa56324b6e0619310910da7ba7b8ee69f0030`.
- Resultado: rendimiento mediano de 937.836 solicitudes/s con una réplica y 493.964 con tres; p95 mediano de 35.021 ms y 76.393 ms, respectivamente; cero errores en las seis ejecuciones. La hipótesis no se cumplió.
- Evidencias y datos: [seis ejecuciones y hashes](data/b3/), [análisis reproducible](analysis/b3/resultados/), [capturas propias](evidencias/nixon/).
- Próximo paso: preparar la demostración de B3.

## Sesión 13 — Script y mediciones del experimento B2
- Fecha y hora: 10/12/2026, 18:53 – 20:20
- Integrantes presentes: Humberto Herrera Barco.
- Actividades realizadas:
  - Elaboración de `experimentos/b2/medir_b2.py`: caída de la base de datos con una solicitud por segundo durante 30 s a través del balanceador Nginx, y terminación forzada del proceso Java con `kill -KILL`; el script registra estados de salud, respuestas, tiempos y código de salida, y genera `SHA256SUMS`.
  - Prueba piloto con una repetición, fuera de `data/`, y medición final con cinco repeticiones por escenario sobre el commit `1dc80ba`
  - Resultados preliminares: las 150 solicitudes durante la caída respondieron 504 a los 15 s; Reservas pasó a `unhealthy` entre 24,0 y 26,7 s y se recuperó entre 5,2 y 9,2 s después de que la base volvió a estar saludable, sin reinicios y con los datos conservados. Tras `kill -KILL`, el contenedor terminó con código 137 y volvió a `healthy` entre 34,9 y 46,6 s.
- Problemas encontrados y solución:
  - La creación de la reserva de referencia devolvía 403 porque la imagen de Reservas no se había reconstruido tras el `git pull`; se levantó el sistema con `--build`.
  - El script se protegió para no sobrescribir CSV existentes y para crear la reserva antes de abrirlos.
  - `SHA256SUMS` se generó con finales de línea CRLF y no podía verificarse en Linux; se convirtió a LF sin modificar los CSV y se ajustó el script para escribirlo siempre con LF.
  - Las respuestas 504 se explican porque Nginx corta a los 15 s (`proxy_read_timeout`) mientras el pool de conexiones espera hasta 30 s; se mantiene así para la medición y se analizará en la discusión.
- Evidencias o commits relacionados: [script B2](experimentos/b2/medir_b2.py), [datos B2](data/b2/), [capturas](evidencias/humberto/).
- Próximo paso: script de análisis de B2 con tablas y gráficos, y redacción de resultados, discusión y conclusiones de B2.

## Sesión 14 — Adaptación y validación automatizada de Postman

- Fecha y hora: 10/12/2026, 22:00 - 23:30.
- Integrantes presentes: Belinda Toaquiza Zambrano.
- Actividades realizadas:
  - Revisión del estado actualizado del repositorio y de los entregables frente a la rúbrica de la práctica experimental.
  - Identificación de las adaptaciones necesarias respecto al contrato OpenAPI y los artefactos Postman del taller preparatorio.
  - Actualización de la colección Postman para el despliegue contenerizado mediante Nginx.
  - Configuración de ocho solicitudes funcionales correspondientes a las cuatro operaciones REST implementadas.
  - Incorporación de comprobaciones automáticas de códigos HTTP, esquemas JSON y reglas de negocio.
  - Configuración de variables de entorno, dos usuarios de prueba mediante JWT y captura dinámica del identificador de reserva.
  - Ejecución de la colección mediante Collection Runner: 32 comprobaciones aprobadas, sin fallos, omisiones ni errores.
  - Validación individual de una reserva cancelada mediante GET, con cuatro comprobaciones aprobadas.
  - Recopilación de tres capturas adicionales de Postman.
  - Actualización de la documentación del API y del inventario de evidencias.
- Problemas encontrados y solución:
  - La colección original incluía una operación de disponibilidad fuera del alcance experimental y ejemplos estáticos sin comprobaciones automáticas. Se adaptó a las cuatro operaciones implementadas, conservando el contrato original como referencia.
  - Se sustituyó el identificador fijo de reserva por una variable dinámica obtenida de la respuesta del POST.
  - Para la consulta individual posterior a la cancelación se utilizó una copia temporal de la solicitud GET, sin alterar la secuencia original de la colección.
- Evidencias o commits relacionados:
  - [Contrato y colección Postman](docs/api/).
  - [Documentación del API](docs/api/README.md).
  - [Collection Runner, primera parte](evidencias/belinda/08a-postman-collection-runner.png).
  - [Collection Runner, segunda parte](evidencias/belinda/08b-postman-collection-runner.png).
  - [Validación individual](evidencias/belinda/09-postman-validacion-endpoint.png).
  - Commit: `Actualizar Postman y automatizar la validacion del API REST`.
- Próximo paso: documentar la trazabilidad con el PFC y los talleres preparatorios, las decisiones de implementación y las referencias bibliográficas en el informe LaTeX.

## Sesión 15 — Documentación técnica y trazabilidad de la implementación

- Fecha y hora: 10/12/2026 - 11/12/2026, 23:30 - 00:05.
- Integrantes presentes: Belinda Toaquiza Zambrano.
- Actividades realizadas:
  - Ampliación del contexto de la práctica experimental y documentación de su relación con la entrega 2 del PFC y los talleres preparatorios.
  - Identificación de los repositorios y revisiones de referencia utilizados durante la adaptación del microservicio.
  - Justificación de las decisiones de reutilización, adaptación, incorporación y delimitación de componentes.
  - Documentación de la correspondencia entre las cuatro operaciones REST implementadas y el contrato OpenAPI original.
  - Descripción de la arquitectura interna, persistencia, migraciones Flyway, control de concurrencia, autenticación JWT y autorización.
  - Documentación de las diferencias y limitaciones respecto al contrato original y la arquitectura completa del PFC.
  - Incorporación de los resultados de las 43 pruebas automatizadas, los diez casos HTTP de integración y las 32 comprobaciones de Postman.
  - Incorporación de evidencias gráficas de ejecución real en el informe LaTeX.
  - Consulta de fuentes académicas mediante SciSpace y contraste con publicaciones editoriales y documentación técnica oficial.
  - Incorporación de cuatro referencias bibliográficas individuales y sus respectivas citas en formato IEEE mediante biblatex.
  - Compilación de prueba del informe y verificación de la bibliografía.
- Problemas encontrados y solución:
  - Biber presentó un error de gestión de archivos temporales en Windows. Se configuró un directorio temporal local para permitir la generación correcta de la bibliografía.
  - Se identificaron advertencias de formato relacionadas con rutas e identificadores extensos en LaTeX y se ajustó su representación.
  - Se descartó una referencia publicada en agosto de 2021 por superar el límite estricto de cinco años establecido para la entrega.
- Evidencias o commits relacionados:
  - [Contexto y trazabilidad](docs/secciones/01-contexto.tex).
  - [Implementación del API y JWT](docs/secciones/04-implementacion-api.tex).
  - [Referencias bibliográficas individuales](docs/bibliografia/belinda.bib).
  - [Evidencias de implementación](evidencias/belinda/).
  - Commit: `Documentar trazabilidad e implementacion del microservicio`.
- Próximo paso: consolidar los aportes individuales, la declaración de uso de inteligencia artificial y actualizar la documentación general del repositorio.

## Sesión 16 — Consolidación documental y cierre de aportes individuales

- Fecha y hora: 11/12/2026, 00:10 - 00:45.
- Integrantes presentes: Belinda Toaquiza Zambrano.
- Actividades realizadas:
  - Revisión del repositorio y verificación de la publicación de los cambios correspondientes a la documentación técnica y bibliográfica.
  - Consolidación de los aportes individuales mediante la descripción de las actividades desarrolladas y los enlaces a los commits significativos.
  - Elaboración de la declaración individual de uso de inteligencia artificial, especificando las herramientas utilizadas y su finalidad.
  - Actualización del README principal con la descripción del proyecto, antecedentes, trazabilidad, tecnologías, estructura del repositorio y requisitos de ejecución.
  - Documentación de la preparación del entorno desde un clon limpio, configuración de variables de entorno, despliegue mediante Docker Compose y generación de tokens JWT.
  - Incorporación de instrucciones de validación mediante Postman, compilación Maven, escalado horizontal y verificación de integridad de los datos experimentales.
  - Consolidación de enlaces a los protocolos, datos, análisis y evidencias de los tres experimentos.
  - Documentación de la secuencia de compilación LaTeX y de la solución comprobada para los problemas de archivos temporales de Biber en Windows.
  - Eliminación del documento temporal CONFIGURACION-PENDIENTE.md debido a la consolidación de su información en la documentación vigente.
  - Actualización del enlace histórico al documento de coordinación técnica en la bitácora, conservando su trazabilidad.
  - Incorporación retrospectiva del registro correspondiente al commit inicial del repositorio, utilizando los datos verificables del historial de Git.
  - Compilación local y revisión de las secciones individuales del informe.
  - Identificación de los entregables grupales pendientes para su consolidación definitiva.
- Problemas encontrados y solución:
  - El documento temporal de coordinación contenía tareas que ya habían sido completadas. Se eliminó para evitar duplicidad e información desactualizada.
  - Se identificó una referencia histórica al documento eliminado dentro de la bitácora. Se sustituyó por un enlace permanente a la revisión correspondiente de GitHub.
  - El commit inicial no contaba con un registro específico en la bitácora. Se incorporó la sesión 0 como registro retrospectivo.
- Evidencias o commits relacionados:
  - [Aportes individuales](docs/secciones/aportes/belinda.tex).
  - [Declaración de uso de IA](docs/secciones/ia/belinda.tex).
  - [README principal](README.md).
  - [Documentación técnica del microservicio](src/servicio-reservas/README.md).
  - [Documentación y validación del API](docs/api/README.md).
  - [Evidencias individuales](evidencias/belinda/).
  - [Historial de commits](https://github.com/BelindaTZ/GA-SUM-03-PE-U2-CLAB/commits/main/).
  - Commit: `Consolidar aportes individuales y documentacion final del proyecto`.
- Próximo paso: coordinación con los integrantes para la revisión grupal, consolidación de los resultados experimentales, video de respaldo, compilación definitiva del informe y preparación de la entrega en el SGA.

## Sesión 17 — Actualización documental y verificación de datos B3

- Fecha y hora: 11/12/2026, 18:43 - 18:47 (America/Guayaquil, UTC-5).
- Integrantes presentes: Nixon Piguave Montaño.
- Actividades realizadas:
  - Incorporación de los aportes individuales y la declaración de uso de IA en las secciones asignadas del informe.
  - Actualización de la guía B3 para reflejar la integración verificada con Compose y Nginx, las mediciones ya realizadas y los pasos para repetir el escalado.
  - Incorporación al manifiesto común de los hashes de los CSV de B2 y verificación de los 13 CSV publicados de B1, B2 y B3.
- Evidencias o archivos relacionados:
  - [Aportes individuales](docs/secciones/aportes/nixon.tex).
  - [Declaración de uso de IA](docs/secciones/ia/nixon.tex).
  - [Guía B3](experimentos/b3/README.md).
  - [Manifiesto de integridad de datos](data/SHA256SUMS).
- Próximo paso: integrar y revisar estos cambios documentales y de integridad en el repositorio compartido.

## Sesión 18 — Medición final y evidencias de B1

- Fechas: 10 y 11 de diciembre de 2026 (America/Guayaquil, UTC-5).
- Responsable: Juliana Emanuel Pino.
- Actividades realizadas:
  - El 10 de diciembre se probó el arranque de ambas imágenes de Reservas con PostgreSQL en un entorno aislado. Luego se midieron el tamaño de la imagen, la compilación sin caché, la reconstrucción con caché y el arranque hasta el estado saludable con el commit e9098c6.
  - Se obtuvieron tres mediciones válidas por variante. La tabla y la gráfica se generaron a partir de esas seis filas. La reducción media de tamaño por pares fue del 64,13 %.
  - El 11 de diciembre, a las 20:17, se registró en una captura el tamaño en bytes de ambas imágenes de la primera repetición y se cotejó con el CSV de la ejecución.
- Problemas encontrados y solución:
  - La tercera compilación de una sola etapa y su primer reintento fallaron al resolver dependencias de Maven Central. Se conservaron los intentos fallidos en los CSV originales y se completó la repetición con el mismo commit y una instancia aislada de PostgreSQL iniciada de nuevo. Se registraron las sumas SHA-256 de los archivos originales.
- Evidencias o commits relacionados:
  - [Datos originales y sumas SHA-256](https://github.com/BelindaTZ/GA-SUM-03-PE-U2-CLAB/commit/c239893).
  - [Análisis final de B1](analysis/b1/resultados-final-20261210/resumen.md).
  - [Captura de tamaños](evidencias/juliana/b1-tamano-imagenes.png).
- Próximo paso: revisión grupal del informe y preparación de la demostración.

## Sesión 19 — Análisis de B2 y documentación de Compose y arquitectura
- Fecha y hora: 11/12/2026, 19:30 – 23:40
- Integrantes presentes: Humberto Herrera Barco.
- Actividades realizadas:
  - Script `analysis/b2/analizar.py`: verifica `SHA256SUMS` y genera las tablas, los gráficos y el contraste de hipótesis de B2.
  - Redacción de resultados, discusión y conclusiones de B2; explicación del Compose línea por línea; arquitectura desplegada con su diagrama en draw.io; README de B2; entorno experimental común; aportes y declaración de IA.
  - Incorporación y cita de dos referencias, una de IEEE Access con DOI y la documentación oficial de Docker.
- Problemas encontrados y solución:
  - Git convertía los CSV de B2 a finales LF al hacer commit y su `SHA256SUMS` fallaba al verificarse desde un clon; se agregó `.gitattributes` para conservar los bytes originales.
  - Se subió por error un borrador sin modificar de la discusión de B2 (`4eb5f7b`); se reescribió en `92e57b1` y se declaró en la sección de IA.
  - Se corrigieron desbordes en la sección del Compose y la mención incorrecta al servicio de Identidad en el protocolo.
- Evidencias o commits relacionados: [análisis B2](analysis/b2/), [diagrama](docs/figuras/), [informe](docs/secciones/).
- Próximo paso: compilación final del informe desde un clon limpio, verificación de los SHA de B1, B2 y B3 con el equipo, video y preparación de la demostración.
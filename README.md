# GA-SUM-03 / PE-U2 — CLAB

Aplicaciones Distribuidas · Semana 7 (7–13 de diciembre de 2026) · Grupo EHPT. Cierre: 12 de diciembre, 23:59.

Microservicio principal: Reservas y Agenda.

## Antecedentes
- [PFC actualizado (E2)](https://github.com/Danxxx777/clab-pfc-7a)
- [Diseño de microservicios](https://github.com/JulianaEmanuel/GA-TL-02-FORM-Taller)
- [Contrato OpenAPI y Postman](https://github.com/JulianaEmanuel/GA-TL-04-FORM-Taller)

La práctica conserva la base tecnológica y las responsabilidades del microservicio de Reservas y Agenda definidas en el PFC, utilizando como contrato de referencia la especificación OpenAPI desarrollada previamente.

Los archivos de Maven Wrapper se recuperan de la revisión `ac37b8b` del PFC, mientras que el contrato OpenAPI y los artefactos Postman corresponden a la revisión `3e6e62f` del taller de diseño del API REST. Se reconoce su procedencia y autoría original.

## Alcance técnico

El despliegue experimental se concentra en el microservicio de Reservas y Agenda, su base de datos PostgreSQL, el monitoreo de contenedores y la infraestructura de balanceo de carga.

Esta delimitación busca reducir el consumo de recursos y facilitar la reproducción de los experimentos. No sustituye la arquitectura completa del PFC.

La implementación se organiza como un proyecto Maven con un único módulo ejecutable. Se conserva Java 25 y Spring Boot 3.5.16, incorporando Spring Data JPA para la persistencia, Spring Security para la autenticación JWT y Spring Boot Actuator para el monitoreo de salud.

La implementación conservará las reglas de negocio,
las validaciones y los mecanismos de seguridad
establecidos en el contrato API.

## Compilación y pruebas locales

Requisitos:

- JDK 25.
- Maven Wrapper 3.9.12, incluido en el repositorio.
- Conexión a Internet para la descarga inicial de dependencias.

Desde la raíz del repositorio, en Windows:

```powershell
.\mvnw.cmd clean verify
```

En Linux:

```bash
sh ./mvnw clean verify
```

Las pruebas iniciales utilizan H2 como base de datos temporal. PostgreSQL se utilizará en el despliegue contenerizado.

La compilación permite verificar la construcción del proyecto y ejecutar las pruebas automatizadas disponibles. No sustituye la validación funcional de los endpoints ni los experimentos sobre Docker.

## Organización
Consultar [REPARTO.md](REPARTO.md), [BITACORA.md](BITACORA.md) y las indicaciones específicas de cada componente.

El desarrollo se realiza de manera incremental, integrando la implementación del microservicio, la infraestructura de despliegue y los experimentos según las responsabilidades establecidas.

## Ejecución — Humberto Herrera Barco, con validación de Belinda Toaquiza Zambrano
Pendiente: documentar requisitos, versiones, preparación local de `.env` a partir de `.env.example`, generación de credenciales de prueba y JWT sin publicar secretos, arranque con `docker compose up --build --wait`, verificación de salud, acceso a Portainer y pruebas Postman. Añadir instrucciones de parada sin borrar volúmenes y comprobación desde clon limpio.

## Reproducibilidad — Juliana Emanuel Pino, Humberto Herrera Barco, Nixon Piguave Montaño
Cada responsable documentará comandos exactos, herramientas, condiciones, repeticiones y salida de su experimento en `experimentos/b1`, `b2` o `b3`. Nixon consolida los enlaces e instrucciones aquí. Verificar integridad de CSV con `data/SHA256SUMS`.

## Informe — Belinda Toaquiza Zambrano (estructura); Humberto Herrera Barco (compilación final)
Desde `docs/`, ejecutar:
```sh
pdflatex -interaction=nonstopmode -halt-on-error main.tex
biber main
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
```
Dependencias: distribución TeX, Biber, babel español, xcolor, geometry, graphicx, booktabs, tabularx, hyperref, csquotes, biblatex y estilo IEEE. El resultado es `docs/main.pdf`. El rojo identifica pendientes; eliminar los marcadores únicamente al completar su contenido.

## Video — todos; Nixon consolida el enlace
Pendiente: URL del video de 5–7 minutos, todos con rostro y voz, demostración completa y un experimento real.

## Entrega
Validar el repositorio público y preparar aparte el PDF identificativo de una página para SGA (fuera de esta estructura, sin responsable individual asignado).

# GA-SUM-03 / PE-U2 — CLAB

## Práctica experimental de la Unidad 2

**Universidad Técnica Estatal de Quevedo**  
**Carrera:** Ingeniería de Software  
**Asignatura:** Aplicaciones Distribuidas  
**Actividad:** GA-PE-U2 — SUM  
**Grupo:** EHPT  
**Semana:** 7 (7–13 de diciembre de 2026)  
**Fecha de entrega:** 12 de diciembre de 2026  

## Integrantes

| Integrante | Responsabilidad principal |
| --- | --- |
| TOAQUIZA ZAMBRANO BELINDA BETZABETH | Implementación del microservicio, JWT, Postman y documentación técnica. |
| EMANUEL PINO JULIANA ROMINA | Dockerfile y experimento B1. |
| HERRERA BARCO HUMBERTO ALDAIR | Docker Compose, arquitectura desplegada y experimento B2. |
| PIGUAVE MONTAÑO NIXON ANTONIO | Balanceador, escalado horizontal y experimento B3. |

## 1. Descripción

CLAB es un sistema de gestión de laboratorios y reservas orientado a organizar el uso de espacios académicos.

La práctica experimental implementa y conteneriza el microservicio de Reservas y Agenda y evalúa el efecto de las decisiones de construcción, recuperación ante fallos y escalado horizontal.

## 2. Antecedentes y trazabilidad

| Antecedente | Repositorio |
| --- | --- |
| Entrega 2 del PFC | [clab-pfc-7a](https://github.com/Danxxx777/clab-pfc-7a/tree/ac37b8b75d49fe70a456a1a2e7d5a0a78951697c) |
| Taller de arquitectura | [GA-TL-02-FORM-Taller](https://github.com/JulianaEmanuel/GA-TL-02-FORM-Taller) |
| Taller de diseño OpenAPI | [GA-TL-04-FORM-Taller](https://github.com/JulianaEmanuel/GA-TL-04-FORM-Taller/tree/3e6e62f21adbffcb3fd55c0410f59504d12ffd98) |

Se recuperaron los archivos de Maven Wrapper del PFC y los artefactos OpenAPI y Postman del taller preparatorio.

La práctica constituye una adaptación funcional y experimental, no una copia íntegra de la entrega 2. Se conserva la responsabilidad del microservicio principal, la base tecnológica y las operaciones seleccionadas del contrato.

Las dependencias de Identidad y Laboratorios se sustituyen experimentalmente por validación local de JWT y un catálogo sintético de laboratorios. Se incorpora Nginx como balanceador para evaluar el escalado horizontal.

Las decisiones, diferencias y limitaciones se detallan en el [informe técnico](docs/secciones/04-implementacion-api.tex).

## 3. Tecnologías

| Componente | Tecnología |
| --- | --- |
| Lenguaje | Java 25 |
| Framework | Spring Boot 3.5.16 |
| Construcción | Maven Wrapper 3.9.12 |
| Persistencia | Spring Data JPA |
| Base de datos | PostgreSQL 17.12 |
| Migraciones | Flyway |
| Seguridad | Spring Security y JWT HS256 |
| Pruebas | JUnit, H2, MockMvc y Postman |
| Contenerización | Docker y Docker Compose v2 |
| Balanceador | Nginx 1.29.4 |
| Administración de contenedores | Portainer CE 2.45.4 |
| Experimentación | Python |
| Documentación | LaTeX, biblatex y Biber |

## 4. Estructura del repositorio

```text
.
├── src/
│   └── servicio-reservas/
│       ├── Dockerfile
│       ├── Dockerfile.single-stage
│       ├── pom.xml
│       └── src/
├── infra/nginx/
├── gateway/
├── scripts/
├── experimentos/
│   ├── b1/
│   ├── b2/
│   └── b3/
├── data/
│   ├── b1/
│   ├── b2/
│   ├── b3/
│   └── SHA256SUMS
├── analysis/
├── evidencias/
├── docs/
│   ├── api/
│   ├── bibliografia/
│   ├── figuras/
│   ├── secciones/
│   ├── main.tex
│   └── main.pdf
├── .dockerignore
├── .env.example
├── .gitignore
├── docker-compose.yml
├── docker-compose.scale.yml
├── pom.xml
├── BITACORA.md
├── REPARTO.md
└── README.md
```

El directorio raíz constituye el contexto de construcción Docker. Por ello, `.dockerignore` se ubica en la raíz y no dentro del módulo Java.

## 5. Requisitos de ejecución

- Git.
- Docker Desktop con contenedores Linux.
- Docker Compose v2.
- PowerShell 7 para los comandos de configuración y generación de JWT.
- Postman Desktop.
- Conexión a Internet para descargar imágenes y dependencias durante la construcción inicial.

Para ejecutar Maven fuera de Docker se requiere adicionalmente JDK 25.

Los experimentos requieren Python y las dependencias descritas en sus respectivos directorios.

## 6. Preparación desde un clon limpio

```powershell
git clone https://github.com/BelindaTZ/GA-SUM-03-PE-U2-CLAB.git
cd GA-SUM-03-PE-U2-CLAB
```

Abrir Docker Desktop y verificar:

```powershell
docker --version
docker compose version
docker info --format '{{.OSType}}'
```

### Variables de entorno

Si todavía no existe `.env`:

```powershell
Copy-Item .env.example .env
```

Generar una contraseña exclusiva para PostgreSQL:

```powershell
[Convert]::ToHexString(
    [System.Security.Cryptography.RandomNumberGenerator]::GetBytes(16)
)
```

Generar un secreto JWT:

```powershell
[Convert]::ToBase64String(
    [System.Security.Cryptography.RandomNumberGenerator]::GetBytes(32)
)
```

Asignar los valores generados a `RESERVAS_DB_PASSWORD` y `CLAB_JWT_SECRET_BASE64` en `.env`.

| Variable | Descripción |
| --- | --- |
| `RESERVAS_DB_NAME` | Nombre de la base de datos. |
| `RESERVAS_DB_USER` | Usuario de PostgreSQL. |
| `RESERVAS_DB_PASSWORD` | Contraseña local de PostgreSQL. |
| `CLAB_JWT_SECRET_BASE64` | Secreto JWT de al menos 32 bytes decodificados. |
| `PORTAINER_HOST_PORT` | Puerto de Portainer; valor predeterminado 9443. |
| `NGINX_HOST_PORT` | Variable opcional; puerto del balanceador, 8080 por defecto. |

No publicar `.env`, contraseñas ni tokens.

Si existe un volumen PostgreSQL previamente inicializado, conservar sus credenciales originales.

## 7. Despliegue contenerizado

Validar la configuración:

```powershell
docker compose --env-file .env -f docker-compose.yml -f docker-compose.scale.yml config --quiet
```

Construir y levantar los servicios:

```powershell
docker compose --env-file .env -f docker-compose.yml -f docker-compose.scale.yml up --build --wait --scale reservas=1
```

Comprobar los contenedores:

```powershell
docker compose --env-file .env -f docker-compose.yml -f docker-compose.scale.yml ps
```

Verificar el microservicio:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8080/health"
```

La respuesta esperada contiene `status: UP`.

### Servicios desplegados

| Servicio | Acceso |
| --- | --- |
| Reservas y Agenda | Puerto interno 8082. |
| PostgreSQL | Puerto interno 5432. |
| Nginx | http://127.0.0.1:8080 |
| Portainer | https://127.0.0.1:9443 |

Los puertos publicados corresponden a la configuración predeterminada.

Portainer requiere realizar su configuración administrativa inicial desde el navegador. Sus credenciales administrativas se establecen localmente.

## 8. Operaciones del API

| Método | Ruta | Funcionalidad |
| --- | --- | --- |
| POST | `/api/v1/reservas` | Crear reserva. |
| GET | `/api/v1/reservas` | Listar reservas paginadas. |
| GET | `/api/v1/reservas/{id}` | Consultar reserva. |
| PATCH | `/api/v1/reservas/{id}` | Cancelar reserva. |
| GET | `/health` | Verificar salud del servicio. |

Las cuatro operaciones de reservas requieren un JWT válido.

La consulta de disponibilidad permanece en el contrato original como antecedente, pero no forma parte de la implementación experimental.

Consultar:

- [Contrato OpenAPI](docs/api/openapi.yaml).
- [Documentación del microservicio](src/servicio-reservas/README.md).
- [Documentación del API y Postman](docs/api/README.md).

## 9. Autenticación y pruebas Postman

Generar un JWT para el usuario propietario de prueba:

```powershell
.\scripts\generar-token.ps1 -IdUsuario 42 -Minutos 120 |
    Set-Clipboard
```

Generar otro JWT para comprobar restricciones de autorización:

```powershell
.\scripts\generar-token.ps1 -IdUsuario 50 -Minutos 120 |
    Set-Clipboard
```

Importar en Postman:

- [Colección](docs/api/clab.postman_collection.json).
- [Entorno](docs/api/clab.postman_environment.json).

Seleccionar el entorno `CLAB - Docker Local` y configurar localmente las variables `token` y `tokenOtroUsuario`.

Ejecutar las ocho solicitudes mediante Collection Runner, en su orden original y con una iteración.

Las instrucciones detalladas se encuentran en [docs/api/README.md](docs/api/README.md).

La colección obtuvo 32 comprobaciones aprobadas en su ejecución del 10 de diciembre de 2026.

## 10. Compilación y pruebas automatizadas

En Windows, desde la raíz:

```powershell
.\mvnw.cmd clean verify
```

En Linux:

```bash
sh ./mvnw clean verify
```

El microservicio cuenta con 43 pruebas automatizadas verificadas mediante Maven.

Las pruebas locales utilizan H2. La integración contenerizada utiliza PostgreSQL y permite comprobar las migraciones Flyway y el comportamiento funcional del API.

## 11. Experimentos

| Experimento | Objetivo | Protocolo y ejecución | Datos | Análisis |
| --- | --- | --- | --- | --- |
| B1 | Efecto del multi-stage build | [B1](experimentos/b1/) | [CSV](data/b1/) | [Análisis](analysis/b1/) |
| B2 | Recuperación ante fallos | [B2](experimentos/b2/) | [CSV](data/b2/) | [Análisis](analysis/b2/) |
| B3 | Escalado horizontal | [B3](experimentos/b3/) | [CSV](data/b3/) | [Análisis](analysis/b3/) |

Cada experimento debe reproducirse siguiendo los comandos, condiciones y repeticiones establecidos por su responsable.

### Escalado horizontal

Para levantar tres réplicas:

```powershell
docker compose --env-file .env -f docker-compose.yml -f docker-compose.scale.yml up --wait --scale reservas=3
```

Para regresar a una réplica:

```powershell
docker compose --env-file .env -f docker-compose.yml -f docker-compose.scale.yml up --wait --scale reservas=1
```

No ejecutar simultáneamente experimentos que puedan alterar las condiciones de medición de otros.

### Integridad de los datos

Los archivos CSV originales y sus sumas de comprobación se conservan en `data/`.

Desde Git Bash:

```bash
cd data
sha256sum -c SHA256SUMS
cd ..
```

La comprobación debe realizarse contra los manifiestos conservados después de las mediciones, sin modificar los datos crudos.

## 12. Detener el sistema

```powershell
docker compose --env-file .env -f docker-compose.yml -f docker-compose.scale.yml down
```

Este comando conserva los volúmenes persistentes.

No utilizar `down -v` si se necesitan conservar los datos de PostgreSQL o Portainer.

## 13. Informe técnico

El documento se desarrolla mediante LaTeX y bibliografías individuales consolidadas mediante biblatex en formato IEEE.

- [Código fuente del informe](docs/main.tex).
- [Informe PDF](docs/main.pdf).
- [Documentación del informe](docs/README.md).

Desde la raíz del repositorio:

```powershell
cd docs

pdflatex -interaction=nonstopmode -halt-on-error main.tex
biber main
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
```

Dependencias: distribución TeX, pdfLaTeX, Biber, babel español, xcolor, geometry, graphicx, booktabs, tabularx, hyperref, csquotes, biblatex y estilo IEEE.

El archivo resultante es `docs/main.pdf`.

### Solución alternativa para errores temporales de Biber en Windows

Si Biber presenta errores de acceso o eliminación de archivos temporales, puede utilizarse un directorio local del usuario:

```powershell
$temporal = Join-Path $env:LOCALAPPDATA "BiberTemp"

New-Item -ItemType Directory -Force $temporal

$env:TEMP = $temporal
$env:TMP = $temporal
$env:PAR_GLOBAL_TMPDIR = $temporal
$env:PAR_GLOBAL_TEMP = $temporal

biber main
```

Después ejecutar las dos compilaciones restantes de pdfLaTeX.

## 14. Evidencias y autoría

- [Evidencias de ejecución](evidencias/).
- [Reparto de responsabilidades](REPARTO.md).
- [Bitácora de trabajo](BITACORA.md).
- [Historial de commits](https://github.com/BelindaTZ/GA-SUM-03-PE-U2-CLAB/commits/main/).

Los resultados y evidencias corresponden a las ejecuciones realizadas por los integrantes del equipo.

## 15. Video de respaldo

**Pendiente de incorporación por el equipo:** enlace al video de 5 a 7 minutos con la participación de todos los integrantes, la demostración funcional y uno de los experimentos.

Responsable de consolidar el enlace: Nixon Piguave Montaño.

## 16. Entrega

Repositorio público de la práctica:

https://github.com/BelindaTZ/GA-SUM-03-PE-U2-CLAB

El PDF identificativo para el SGA se prepara por separado y contiene los datos del equipo y la URL completa del repositorio.

Fecha límite: 12 de diciembre de 2026, 23:59.
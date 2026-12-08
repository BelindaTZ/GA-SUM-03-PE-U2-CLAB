# Reparto de trabajo — GA-SUM-03 / PE-U2

| Integrante | Bloque | Entregables principales |
|---|---|---|
| TOAQUIZA ZAMBRANO BELINDA BETZABETH | Implementación inicial | Base E2, API, JWT, Postman, plantilla LaTeX, README y gitignore |
| EMANUEL PINO JULIANA ROMINA | Dockerfile y B1 | Imágenes, caché, healthcheck, scripts, CSV, análisis B1 |
| HERRERA BARCO HUMBERTO ALDAIR | Compose y B2 | Redes, volúmenes, Portainer, entorno, reinicio, diagrama, scripts, CSV, análisis B2 y compilación final |
| PIGUAVE MONTAÑO NIXON ANTONIO | Balanceo y B3 | Nginx/Gateway, escalado, carga, scripts, CSV, análisis B3, conceptos y enlace del video |

## Belinda
- Importar código vigente de E2 con procedencia (commit de origen, licencia/permiso y autores); conservar Maven Wrapper y módulos necesarios. No modificar repositorios originales.
- Importar contrato y colección del taller; adaptar POST `/api/v1/reservas`, GET `/api/v1/reservas/{id}`, PATCH `/api/v1/reservas/{id}`; listado opcional. Respetar esquemas, estados, errores, JWT, persistencia y transacciones. Coordinar con Humberto las variables y salud de BD; con Nixon el endpoint de lectura.
- Postman: éxito de las tres operaciones, sin token (401), validación automática de estados y estructura; cubrir errores relevantes. Preparar datos de prueba y mecanismo de obtención de JWT local.
- Documentar contexto, trazabilidad API, aportar una referencia reciente y evidencias propias.

## Juliana
- Dockerfile multietapa y equivalente de etapa única, versiones fijas oficiales, usuario no root, dependencias antes de fuentes, caché, healthcheck, exclusiones efectivas según contexto Docker.
- B1: comparar tamaño, build sin caché y con caché tras cambio de una línea, arranque saludable; mínimo 3 repeticiones por condición; mismas condiciones y código equivalente. Scripts, CSV, tablas y figuras generadas, hipótesis previa, protocolo, discusión y conclusión. Dos referencias, al menos una indexada con DOI.

## Humberto
- Compose: Reservas, PostgreSQL persistente, Portainer, redes, arranque condicionado a BD saludable y reinicio automático; conservar Identidad/Laboratorios/Gateway si son necesarios. `.env.example` sin secretos reales. Coordinar healthcheck que refleje caída de BD y códigos de error con Belinda y Juliana.
- B2: cinco repeticiones; detener BD, registrar API y salud, restaurar; provocar fallo del proceso del microservicio y medir recuperación automática. Distinguir fallo de `docker stop` administrativo; no simular recuperación manual como automática.
- Diagrama editable y exportación, explicación Compose, scripts, CSV, análisis B2. Dos referencias, al menos una indexada con DOI. Compilar informe final y revisar integridad de CSV con el equipo.

## Nixon
- Balanceador Nginx o Gateway adaptado, sin puertos fijos por réplica ni nombre de contenedor fijo; revisar limitación de solicitudes y distribución real.
- B3: 1 vs 3 réplicas, al menos 500 solicitudes y 20 clientes simultáneos por ejecución, mínimo 3 repeticiones por escenario; mismo endpoint de lectura, JWT y datos. Registrar media, p95, solicitudes/s, porcentaje de errores; comprobar distribución.
- Scripts, CSV, tablas, gráficos, discusión, conclusión, conceptos de unidad; una referencia indexada con DOI. Consolidar instrucciones de experimentos y enlace del video en README.

## Acuerdos comunes
- Hipótesis escritas antes de medir. Medir sobre versión integrada estable; documentar commit, hardware, SO, Docker, herramientas y condiciones. No fabricar resultados.
- Cada integrante: mínimo 3 commits significativos propios, actividad grupal en al menos 3 días distintos, mínimo 2 capturas propias como reparto de las 8 exigidas (usuario, hostname, fecha/hora), bitácora, aportes e IA individuales.
- CSV crudos sin editar; SHA256SUMS generado tras cada captura de datos y verificado antes de entregar. Scripts generan tablas y gráficos. No publicar secretos.
- Referencias: mínimo 6 de los últimos 5 años, 3 artículos indexados con DOI verificable, IEEE con biblatex; comprobar metadatos.
- Video 5–7 min, todos con rostro y voz; demostración completa y un experimento. Todos preparados para demostración en vivo desde clon limpio.
- Lunes/martes: base, implementación, infraestructura e hipótesis; miércoles: integración; jueves: mediciones; viernes: análisis y video; sábado: validación y entrega antes de 23:59.
- El PDF identificativo SGA se prepara aparte, sin asignación individual en este reparto.

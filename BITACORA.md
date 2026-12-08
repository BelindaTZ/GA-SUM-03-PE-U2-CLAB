# Bitácora del equipo

Responsables: todos. Añadir una entrada por sesión real, sin inventar fechas, asistencia ni resultados.

## Plantilla de registro (duplicar por sesión)
- Fecha y hora:
- Integrantes presentes:
- Actividades realizadas:
- Problemas encontrados y solución:
- Evidencias o commits relacionados:
- Próximo paso:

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

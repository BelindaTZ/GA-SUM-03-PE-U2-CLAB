# b1

**Responsable:** Juliana Emanuel Pino.

Crear script que lea CSV originales y produzca tablas y gráficos reproducibles. Documentar dependencias y comandos. No modificar los CSV ni escribir resultados manualmente. Incorporar salidas al informe.

## Generar el resumen y el gráfico

Desde la raíz del repositorio, usar Python 3. Sustituir el nombre de ejemplo por el del CSV original.

```powershell
py -3 analysis/b1/analizar.py data/b1/base-FECHA.csv --salida analysis/b1/resultados
```

El comando genera `resumen.md` y `comparacion.svg` en la carpeta de salida. La reducción de tamaño se calcula emparejando ambas variantes por repetición. Las medias usan las mediciones presentes en cada columna y muestran cuántas observaciones se usaron. Los campos vacíos quedan fuera de su media y el resumen indica cuántas filas registraron algún fallo.

## Resultados preliminares del 8 de diciembre de 2026

La [tabla](resultados-base-20261208-215539-591065/resumen.md) y la [gráfica](resultados-base-20261208-215539-591065/comparacion.svg) se generaron con el [CSV original](../../data/b1/base-20261208-215539-591065.csv) del commit bf9ead8. Cubren el tamaño de las imágenes y los tiempos de compilación con y sin caché, con tres repeticiones por variante. El arranque saludable con PostgreSQL queda pendiente de la ejecución integrada.

## Resultados finales del 10 de diciembre de 2026

La [tabla](resultados-final-20261210/resumen.md) y la [gráfica](resultados-final-20261210/comparacion.svg) comparan las cuatro métricas en tres repeticiones válidas por variante del commit e9098c6.

El [CSV derivado](resultados-final-20261210/mediciones-validas.csv) conserva las cinco filas con estado ok de la [ejecución inicial](../../data/b1/base-20261210-195723-363134.csv) y añade la tercera repetición de una etapa del [reintento exitoso](../../data/b1/reintento-20261210-210234-una-etapa-r3.csv). Los fallos de resolución de dependencias se conservan en los CSV originales, incluido el [primer reintento](../../data/b1/reintento-20261210-una-etapa-r3.csv). El reintento exitoso usó el mismo commit y un PostgreSQL aislado iniciado de nuevo.

# Análisis reproducible de B3

`analizar.py` lee las salidas originales de `experimentos/b3/carga.py`, comprueba
su integridad y genera las comparaciones de una y tres réplicas. No ejecuta carga
ni modifica los datos crudos.

## Preparación

Requisitos: Python 3.11 o superior y las dependencias fijadas en este directorio.
Desde la raíz del repositorio:

```powershell
python -m pip install -r analysis/b3/requirements.txt
```

Matplotlib 3.11.0 es la versión utilizada para verificar este análisis. Para
registrar las versiones de una ejecución, consultar también `validacion.json`.

## Datos de entrada

Se requieren **seis ejecuciones completas**, con las repeticiones 1, 2 y 3 para
cada escenario. Cada directorio producido por el generador debe conservar:

```text
data/b3/
  1r-r1/requests.csv, summary.json, environment.json, SHA256SUMS
  3r-r1/requests.csv, summary.json, environment.json, SHA256SUMS
  1r-r2/requests.csv, summary.json, environment.json, SHA256SUMS
  3r-r2/requests.csv, summary.json, environment.json, SHA256SUMS
  1r-r3/requests.csv, summary.json, environment.json, SHA256SUMS
  3r-r3/requests.csv, summary.json, environment.json, SHA256SUMS
```

Los nombres de directorio pueden variar: el escenario y la repetición se leen
de los metadatos y se contrastan con cada fila. No se mezclan automáticamente
campañas distintas ni se eligen las ejecuciones con mejores resultados.

Antes de medir, registrar el entorno real mediante `--environment-file` del
generador: CPU, RAM total, RAM asignada a Docker, versiones Docker/Compose,
límites por réplica y otras condiciones compartidas. El mismo objeto de entorno
debe utilizarse en las seis ejecuciones. El token se introduce por `B3_TOKEN`
y no se guarda: el analizador no puede comprobar que el JWT haya sido el mismo.

Las ejecuciones fallidas o interrumpidas se conservan. Si una campaña contiene
repeticiones adicionales, documentar qué sucedió y seleccionar explícitamente
una campaña mediante `--input`, sin modificar ni borrar los originales. Una
selección posterior a observar el rendimiento puede sesgar las conclusiones.

## Validación y generación

```powershell
python analysis/b3/analizar.py --input data/b3 --validate-only
python analysis/b3/analizar.py --input data/b3 --output analysis/b3/resultados
```

El primer comando no crea archivos. El segundo exige un directorio de salida
nuevo, fuera de los datos crudos. Si no hay mediciones, devuelve código 2 sin
crear tablas o gráficas. El código 0 indica validación o generación correcta;
no significa que se haya cumplido la hipótesis.

Se verifican:

- Los hashes de CSV, resumen y entorno, sin regenerar los manifiestos de entrada.
- Exactamente una ejecución de cada escenario/repetición, con al menos 500 filas,
  IDs únicos y consecutivos y al menos 20 clientes configurados.
- Finalización completa, fechas UTC, números finitos y coherencia entre éxito,
  estado HTTP, error y metadatos.
- Igualdad de commit, URL, carga, concurrencia, calentamiento, timeout, estado
  esperado, cabecera de instancia y entorno registrado entre las ejecuciones.
- Métricas recalculadas desde los CSV frente al resumen original. El tiempo
  total del lote se toma de `summary.json`, porque incluye planificación y
  escritura y no puede reconstruirse exactamente con los tiempos de inicio.
- Una o tres instancias distintas identificadas, según el escenario. Toda
  respuesta correcta debe tener cabecera de instancia. Los fallos de transporte
  pueden carecer de ella y se contabilizan como solicitudes sin cabecera.

Una cabecera que contenga varias instancias separadas por comas provoca un error:
revisar los reintentos del proxy. Un hash válido solo comprueba consistencia con
el manifiesto conservado; no demuestra por sí solo el origen de una medición.
La identificación de instancias debe contrastarse con contenedores y logs.

## Archivos generados

| Archivo | Contenido |
|---|---|
| `por_ejecucion.csv` | Las seis ejecuciones y sus métricas recalculadas. |
| `por_escenario.csv` | Mediana, mínimo y máximo de cada métrica, con tres repeticiones por escenario. |
| `distribucion.csv` | Identificadores reales de backend y número y porcentaje de solicitudes por ejecución. |
| `comparacion.json` | Variación del rendimiento, reducción del p95 y evaluación conjunta de la hipótesis previa. |
| `tabla_ejecuciones.tex`, `tabla_escenarios.tex`, `hipotesis.tex` | Tablas y contraste numérico para el informe. |
| `latencias`, `rendimiento`, `errores`, `distribucion` | Cuatro figuras en PNG y PDF. |
| `validacion.json` | Condiciones compartidas, versiones del análisis y hashes de sus fuentes. |
| `SHA256SUMS` | Hashes de los archivos generados. |

Las figuras de métricas muestran barras de la mediana, puntos de las tres
repeticiones y extremos mínimo/máximo. **Los extremos no son intervalos de
confianza.** En distribución, las instancias se ordenan alfabéticamente dentro
de cada ejecución; el color no identifica al mismo contenedor entre ejecuciones.
El mapeo exacto se conserva en `distribucion.csv`.

Los CSV de salida conservan precisión numérica; las tablas LaTeX muestran tres
decimales. Los cálculos no utilizan los valores redondeados de las tablas.

## Criterio de comparación

Cada ejecución conserva su propia media, p95, rendimiento y porcentaje de errores.
Se calcula la mediana de cada métrica sobre las tres repeticiones, sin agrupar las
1500 latencias para sustituir las repeticiones.

- Incremento del rendimiento: `100 * (mediana_3r / mediana_1r - 1)`.
- Reducción del p95: `100 * (1 - mediana_3r / mediana_1r)`.
- La hipótesis exige aumento de rendimiento de al menos 20 %, reducción del p95
  de al menos 10 % y errores de 1 % o menos **en cada una de las seis ejecuciones**.

El p95 sigue el rango más cercano `ceil(0.95 * n)`. Media y p95 incluyen los
fallos, y el rendimiento incluye todas las solicitudes completadas, por lo que
siempre se interpreta junto con el porcentaje de errores. Si una referencia
vale cero y no permite calcular una variación, la hipótesis queda no evaluable.
El contraste es descriptivo: tres repeticiones no prueban significancia
estadística ni eliminan los límites de ejecutar todo en una sola máquina.

## Incorporación al informe

La sección `docs/secciones/06-b3.tex` incorpora las tablas y las cuatro figuras
cuando existe `analysis/b3/resultados/tabla_ejecuciones.tex`. Hasta entonces,
el informe indica que las mediciones están pendientes. Desde `docs/`, compilar:

```powershell
pdflatex -interaction=nonstopmode -halt-on-error main.tex
biber main
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
```

Para usar otro directorio de salida, ajustar explícitamente la ruta en la sección
del informe. La discusión y la conclusión final requieren revisar las mediciones
y el entorno; no se completan únicamente por generar las figuras.

## Pruebas técnicas

```powershell
python -B -m unittest discover -s analysis/b3/tests -v
```

Los datos de prueba se construyen dentro de directorios temporales y se eliminan
al finalizar. No son datos del experimento y no se guardan en `data/` ni en el
informe. Las pruebas no necesitan Docker, JWT ni el servicio integrado.

Para comprobarlo en mi equipo y registrar la sesión, ejecutar en PowerShell
desde la raíz del clon actualizado:

```powershell
whoami
hostname
Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz'
python --version
python -B -m unittest discover -s analysis/b3/tests -v
```

Una captura de esta salida documenta la verificación de desarrollo. Para B3
también se requieren capturas de la carga real sobre las réplicas, los
contenedores y la distribución, junto con sus CSV originales. Esa práctica se
realizará después de integrar la API, el Dockerfile, Compose y el balanceador.

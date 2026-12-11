# B3: escalado horizontal

## Objetivo e hipótesis previa

Comparar un despliegue de una réplica con otro de tres réplicas del servicio de
Reservas y Agenda, accediendo siempre a través del mismo balanceador.

Hipótesis: con tres réplicas, la mediana del rendimiento de las tres repeticiones
será al menos un 20 % mayor y la mediana del p95 será al menos un 10 % menor que
con una réplica, manteniendo el porcentaje de errores en 1 % o menos en cada
ejecución. Son umbrales que se comprobarán; no representan resultados obtenidos.
Compartir CPU y base de datos puede impedir que se cumplan.

## Requisitos para la medición integrada

- Python 3.11 o superior; el script utiliza únicamente la biblioteca estándar.
- Docker y Compose con el sistema integrado saludable y los datos preparados.
- Mismo endpoint GET de lectura, recurso existente y JWT válido para los dos escenarios.
- Balanceador accesible desde el equipo que genera la carga.
- Réplicas sin puertos de host ni `container_name` fijos por instancia.
- Cabecera `X-B3-Upstream` que identifique la instancia que atendió la petición,
  o una cabecera equivalente indicada con `--upstream-header`.
- Commit integrado estable, sin cambios locales que alteren el experimento.

El argumento `--replicas` etiqueta el escenario: **no crea ni cuenta contenedores**.
El escalado y la comprobación de distribución se verificaron con Compose y Nginx
antes de ejecutar las seis mediciones oficiales conservadas en `data/b3/`. Esas
mediciones se realizaron sobre la revisión `c9efa56`. Para repetirlas, escalar el
servicio real antes de ejecutar el script y registrar la revisión efectivamente
desplegada.

Desde la raíz del repositorio, usar una de estas escalas y esperar a que los
servicios estén saludables antes de cada lote:

```powershell
docker compose -p clab-b3-nixon --env-file .env -f docker-compose.yml -f docker-compose.scale.yml up -d --wait --scale reservas=1
docker compose -p clab-b3-nixon --env-file .env -f docker-compose.yml -f docker-compose.scale.yml up -d --wait --scale reservas=3
```

## Protocolo

1. Registrar antes de medir el commit, SO, CPU, RAM total y asignada a Docker,
   versiones de Docker/Compose, límites de recursos y estado de los contenedores.
2. Preparar una reserva que no se modificará durante el experimento. Acordar la
   ruta real de lectura y la obtención local del JWT según el contrato integrado.
3. Mantener el mismo equipo, endpoint, datos, JWT, límites, calentamiento y carga.
   Evitar otros experimentos o aplicaciones que compitan por CPU, disco o red.
4. Ejecutar las condiciones en orden alternado: 1r-r1, 3r-r1, 1r-r2, 3r-r2,
   1r-r3, 3r-r3. Esperar a que las réplicas estén saludables en cada cambio.
   Esperar 15 segundos entre ejecuciones, además del tiempo de estabilización.
5. Por ejecución, realizar 20 solicitudes secuenciales de calentamiento, excluidas
   de las métricas, seguidas de 500 solicitudes medidas con hasta 20 clientes
   concurrentes. Cada cliente espera la respuesta para enviar otra solicitud.
   La concurrencia configurada es 20; al finalizar el lote disminuyen las
   solicitudes en vuelo. No se fija una tasa de llegada ni se reintentan fallos.
6. Usar tiempo límite de socket de 10 segundos y estado esperado 200. No es un
   plazo total por solicitud: una respuesta que sigue enviando datos puede durar
   más. Si se cambia un parámetro, repetir todas las condiciones con el nuevo valor.
7. Conservar cada ejecución en un directorio nuevo. No borrar fallos para mejorar
   las métricas. Un calentamiento fallido impide iniciar la medición y devuelve 2.
   Un lote con errores devuelve 1 y conserva las mediciones. Éxito completo devuelve 0.
8. Revisar los identificadores de backend y los logs del balanceador. En 3 réplicas
   debe observarse participación de las tres instancias. Un campo vacío no prueba
   distribución y varias direcciones separadas por comas pueden indicar reintentos
   del proxy. Configurar y documentar sus reintentos antes de medir.
9. Generar las comparaciones, tablas y gráficos desde los CSV conservados. Evaluar
   la hipótesis usando las medianas de las tres métricas por escenario y discutir
   errores, variabilidad y limitaciones de una sola máquina.

## Ejecución manual desde la raíz del repositorio integrado

En PowerShell, definir la URL real del GET protegido y leer el token sin mostrarlo:

```powershell
$env:B3_URL = Read-Host 'URL completa del GET de lectura a través del balanceador'
$tokenLocal = Read-Host 'JWT válido, sin el prefijo Bearer' -AsSecureString
$env:B3_TOKEN = [System.Net.NetworkCredential]::new('', $tokenLocal).Password
python experimentos/b3/carga.py --url "$env:B3_URL" --replicas 1 --repetition 1 --output data/b3/1r-r1
Remove-Item Env:B3_TOKEN
Remove-Variable tokenLocal
```

La URL depende de la integración; no usar una ruta ni un puerto supuestos. El
script obtiene `git rev-parse HEAD` desde el directorio actual. Fuera del clon,
`--revision` permite indicar explícitamente el commit integrado real.

Si se registró el entorno en un JSON local, añadir
`--environment-file ruta/al/entorno.json`. Ese archivo debe ser un objeto JSON con
hardware, memoria, versiones y condiciones reales, sin contraseñas ni tokens.
El script registra automáticamente SO, nombre del equipo, Python, procesador y
CPU lógicas; la RAM, Docker y sus límites se documentan por separado o en ese JSON.

Para las siguientes condiciones, cambiar `--replicas`, `--repetition` y `--output`
según el orden del protocolo, después de escalar y verificar la salud. Renovar el
JWT cuando sea necesario y documentarlo; asegurar que no expire durante un lote.

Cada directorio contiene:

| Archivo | Contenido |
|---|---|
| `requests.csv` | Una fila por solicitud medida: tiempo UTC, latencia en ms, estado, bytes, éxito, error, backend, escenario, repetición y commit. |
| `summary.json` | Media, p95, solicitudes/s, errores y conteo por backend calculados por el script. |
| `environment.json` | Configuración, fechas, commit y datos del entorno; sin el JWT. |
| `SHA256SUMS` | Hashes de los tres archivos anteriores. |

El CSV se escribe en orden de finalización. `request_id` permite identificar cada
solicitud; no es una secuencia de llegada al servidor. `status_code=0` significa
que no se recibieron cabeceras HTTP válidas. Una lectura interrumpida puede
conservar estado HTTP y seguir contando como error. No se almacenan cuerpos.

## Definición de las métricas

- Latencia: desde el inicio del intento HTTP hasta leer todo el cuerpo o detectar
  el fallo. Incluye conexión/TLS cuando corresponde. Excluye espera en la cola de
  tareas; no equivale al tiempo interno del servidor.
- Media y p95: sobre las solicitudes registradas, incluidas las fallidas. p95 usa
  rango más cercano: posición `ceil(0.95 * n)` en las latencias ordenadas.
- Rendimiento: solicitudes completadas dividido por el tiempo total del lote
  medido, incluida la gestión de hilos y escritura del CSV. Incluye fallos; se
  informa siempre junto con su porcentaje.
- Error: estado distinto al esperado o excepción de transporte/lectura. No se
  valida el esquema del cuerpo; esa validación corresponde a Postman.

No combinar todas las latencias para sustituir las repeticiones: conservar cada
ejecución y comparar también su variabilidad. Un lote interrumpido con
`complete=false` no cuenta como repetición completa. Conservarlo e investigar
antes de ejecutar nuevamente en otro directorio.

Verificar hashes sin modificar los archivos, desde el directorio de una ejecución:

```powershell
Get-Content SHA256SUMS | ForEach-Object {
    $hashEsperado, $archivoMedido = $_ -split '  ', 2
    $hashActual = (Get-FileHash -LiteralPath $archivoMedido -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($hashActual -ne $hashEsperado) { throw "Integridad incorrecta: $archivoMedido" }
}
```

El manifiesto común `data/SHA256SUMS` incluye los CSV publicados de B1, B2 y B3.
Al incorporar nuevas ejecuciones, verificar sus hashes, añadir sus rutas al
manifiesto y conservar los CSV originales sin modificaciones.

## Verificación del script

```powershell
python -m unittest discover -s experimentos/b3/tests -v
```

Las pruebas levantan un servidor HTTP local temporal para comprobar carga,
autenticación, errores y métricas. Sus archivos se eliminan automáticamente y
no constituyen mediciones ni evidencias de CLAB.

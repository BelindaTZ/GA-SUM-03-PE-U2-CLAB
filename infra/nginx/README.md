# Balanceador Nginx para B3

Esta configuración añade Nginx al Compose existente sin publicar el puerto de
las réplicas de Reservas. El servicio de Nginx se conecta a la red `clab`,
atiende en el puerto local 8080 y reenvía las solicitudes a
`reservas:8082`. La imagen oficial está fijada en `1.29.4-alpine` para disponer
de la resolución dinámica `resolve` en grupos `upstream` de Nginx Open Source.

## Preparación

Se necesita Docker Desktop con el motor Linux iniciado y Docker Compose v2.
Desde la raíz del clon actualizado, en PowerShell:

```powershell
Copy-Item .env.example .env
```

Completar `.env` con credenciales locales de prueba, sin publicar secretos.
Si el puerto 8080 está ocupado, se puede configurar `NGINX_HOST_PORT` en el
`.env` local. El puerto publicado se vincula a `127.0.0.1`.

Antes de iniciar los contenedores, validar que Compose integre correctamente
el archivo principal y el override:

```powershell
docker compose --env-file .env -f docker-compose.yml -f docker-compose.scale.yml config --quiet
```

## Escalado manual y comprobación propia

La primera ejecución práctica verifica salud y distribución por Nginx; todavía
no cuenta como una de las seis mediciones de B3.

```powershell
docker compose --env-file .env -f docker-compose.yml -f docker-compose.scale.yml up --build --wait --scale reservas=1
docker compose --env-file .env -f docker-compose.yml -f docker-compose.scale.yml ps
1..30 | ForEach-Object { (Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8080/health').Headers['X-B3-Upstream'] }
docker compose --env-file .env -f docker-compose.yml -f docker-compose.scale.yml up -d --wait --scale reservas=3
Start-Sleep -Seconds 6
docker compose --env-file .env -f docker-compose.yml -f docker-compose.scale.yml ps
1..90 | ForEach-Object { (Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8080/health').Headers['X-B3-Upstream'] } | Group-Object | Select-Object Name,Count
docker compose --env-file .env -f docker-compose.yml -f docker-compose.scale.yml logs --tail 40 gateway
```

El primer bloque muestra una sola dirección de backend. En el segundo, se debe
observar una dirección por cada réplica y tráfico en las tres. La dirección es
dinámica; no hay que fijar nombres o puertos por réplica. El script que consulta
`/health` es solo una comprobación de la infraestructura.

Tomar las capturas en el equipo local. Antes de iniciar, mostrar en la misma
ventana el usuario, hostname y fecha/hora; por ejemplo:

```powershell
whoami
hostname
Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz'
```

Guardar las capturas propias en `evidencias/nixon/`. La evidencia debe mostrar
la salida real de `docker compose ps` y el resultado de la distribución. No
modificar las imágenes ni los CSV para presentarlos como ejecución.

## Validación y límites

El grupo `upstream` usa el DNS integrado de Docker (`127.0.0.11`) y vuelve a
resolver `reservas` cada cinco segundos. `least_conn` dirige cada solicitud al
backend con menos conexiones activas. `proxy_next_upstream off` evita que el
proxy reintente una operación contra otra réplica y que una sola solicitud
aparezca como varios backends en `X-B3-Upstream`.

La cabecera `X-B3-Upstream` devuelve la dirección de la instancia seleccionada;
los registros de Nginx también guardan dirección y estado del upstream. El
balanceador reenvía `Authorization` para conservar el JWT de la petición.
`/nginx-health` verifica Nginx; `/health` lo reenvía al servicio. Estas rutas
no sustituyen la comprobación de un endpoint de lectura protegido.

Las mediciones oficiales se ejecutarán solamente cuando Reservas tenga un GET
funcional, una reserva de prueba y validación de JWT. Entonces se usará el mismo
GET, token, datos y configuración con las dos cantidades de réplicas, siguiendo
`experimentos/b3/README.md`. No iniciar ni reportar mediciones B3 a partir de
este smoke check.

Para detener el despliegue sin borrar el volumen de PostgreSQL:

```powershell
docker compose --env-file .env -f docker-compose.yml -f docker-compose.scale.yml down
```

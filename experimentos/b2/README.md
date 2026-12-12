# b2

**Responsable:** Humberto Herrera Barco.

Experimento de recuperación ante fallos: caída de la base de datos de Reservas y terminación forzada del proceso Java. Cinco repeticiones por escenario.

## Requisitos

- Docker Desktop con Compose v2 y Python 3.10 o superior (solo biblioteca estándar).
- `.env` creado a partir de `.env.example`.
- PowerShell, desde la raíz del repositorio.

## Ejecución

1. Levantar el sistema con Nginx y una réplica de Reservas. Usar `--build` si el código cambió desde la última vez:

   ```powershell
   docker compose -f docker-compose.yml -f docker-compose.scale.yml up -d --build --wait
   ```

2. Generar un JWT que no venza durante la medición (unos 15 minutos):

   ```powershell
   $env:B2_TOKEN = .\scripts\generar-token.ps1 -Minutos 180
   ```

3. Prueba piloto con una repetición, fuera de `data/`:

   ```powershell
   py experimentos\b2\medir_b2.py --repeticiones 1 --pausa 5 --salida $env:TEMP\b2-piloto
   ```

4. Medición completa:

   ```powershell
   py experimentos\b2\medir_b2.py
   ```

El script crea una reserva de referencia y luego:

- **Escenario 1:** detiene `db-reservas`, envía una solicitud por segundo durante 30 s a `GET /api/v1/reservas/{id}` a través de Nginx, registra cuándo Reservas pasa a `unhealthy`, reinicia la base y mide la recuperación.
- **Escenario 2:** identifica el PID de Java dentro del contenedor, lo termina con `kill -KILL`, lee el código de salida del evento `die` de `docker events` y mide la vuelta a `healthy`.

Entre repeticiones espera 30 s con todos los servicios saludables. Opciones: `--escenario caida_bd|reinicio_proceso|ambos`, `--repeticiones`, `--duracion-caida`, `--pausa`, `--salida`.

## Salida

En `data/b2/`: `caida_bd.csv`, `respuestas_caida_bd.csv`, `reinicio_proceso.csv` y `SHA256SUMS`. El formato está descrito en [data/b2/README.md](../../data/b2/README.md). El script no sobrescribe CSV existentes; para repetir la medición, usar otra carpeta con `--salida`.

Verificar la integridad en PowerShell:

```powershell
Get-Content data\b2\SHA256SUMS | ForEach-Object { $h, $n = $_ -split '  '; if ((Get-FileHash "data\b2\$n").Hash -eq $h.ToUpper()) { "$n OK" } else { "$n FALLA" } }
```

En Linux: `cd data/b2 && sha256sum -c SHA256SUMS`.

## Análisis

```powershell
py analysis\b2\analizar.py
```

Requiere `matplotlib`. Verifica `SHA256SUMS` antes de analizar y genera tablas y gráficos en `analysis/b2/resultados/`.

## Condiciones

- Medición del 10/12/2026 sobre el commit `1dc80ba`, con una réplica y en un solo equipo.
- No usar el equipo para tareas pesadas durante la medición.
- `init: true` en el Compose es necesario: sin él, Java es el PID 1 y `kill -KILL` desde dentro del contenedor no tiene efecto.

## Detener

```powershell
docker compose -f docker-compose.yml -f docker-compose.scale.yml down
```

No usar `down -v`, porque borra los volúmenes con los datos.

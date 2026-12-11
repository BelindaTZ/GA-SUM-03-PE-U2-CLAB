# b2

**Responsable:** Humberto Herrera Barco.

Guardar aquí los CSV originales producidos por el script de B2, sin editar. No agregar datos ficticios. Coordinar SHA256SUMS.

## Formato propuesto

Las horas se registran en formato ISO 8601 con zona horaria. Si una medición no se completó, dejar su campo vacío y explicar en `estado` dónde falló.

### `caida_bd.csv`: resumen por repetición

```csv
fecha_hora,commit_base,repeticion,hora_detencion_bd,hora_unhealthy,segundos_a_unhealthy,solicitudes_realizadas,respuestas_503,respuestas_2xx,respuestas_otras,hora_bd_saludable,hora_healthy,segundos_bd_a_healthy,reinicios_reservas,datos_conservados,estado
```

- `reinicios_reservas`: diferencia del contador de reinicios de Docker durante la repetición; se espera 0.
- `datos_conservados`: `si` o `no`, según si la reserva creada antes de la caída sigue disponible.

### `respuestas_caida_bd.csv`: una fila por solicitud durante la caída

```csv
fecha_hora,repeticion,endpoint,codigo_http,codigo_error,milisegundos
```

### `reinicio_proceso.csv`: terminación forzada del proceso Java

```csv
fecha_hora,commit_base,repeticion,motivo_terminacion,hora_terminacion,hora_fin_contenedor,codigo_salida_contenedor,hora_inicio_contenedor,hora_healthy,segundos_a_healthy,reinicios_antes,reinicios_despues,estado
```

- `motivo_terminacion`: comando y señal usados, por ejemplo `kill -KILL <PID> dentro del contenedor (proceso java)`.
- `hora_fin_contenedor` y `hora_inicio_contenedor`: valores `State.FinishedAt` y `State.StartedAt` de `docker inspect`.
- `segundos_a_healthy`: desde `hora_terminacion` hasta `hora_healthy`.
- `reinicios_antes` y `reinicios_despues`: contador de reinicios de Docker; la diferencia esperada es 1.

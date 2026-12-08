# b1

**Responsable:** Juliana Emanuel Pino.

Guardar aquí los CSV originales producidos por los scripts, sin editar. Registrar fecha, escenario, repetición, unidad, commit y entorno según corresponda. No agregar datos ficticios. Coordinar SHA256SUMS.

## Formato propuesto

Usar una fila por variante y repetición, con encabezado:

```csv
fecha_hora,commit_base,variante,repeticion,imagen_base_bytes,build_sin_cache_segundos,rebuild_con_cache_segundos,arranque_saludable_segundos,estado
```

Usar `multietapa` o `una_etapa` en la columna `variante`. Registrar en `estado` si la ejecución terminó o dónde falló. Si una medición no se completó, dejar su campo vacío. Documentar en el protocolo qué imagen se usa para medir el arranque.

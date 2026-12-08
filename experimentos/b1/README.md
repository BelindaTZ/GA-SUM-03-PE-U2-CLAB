# b1

**Responsable:** Juliana Emanuel Pino.

Crear scripts ejecutables y documentar comandos, versiones, preparación, condiciones y limpieza. Tamaño de imagen, build sin caché, reconstrucción con caché tras cambio de línea, arranque saludable. Mínimo 3 repeticiones por condición. Guardar CSV crudos en `data/b1/`. Formular hipótesis antes de ejecutar.

## Secuencia de medición

- Antes de ejecutar, escribir la hipótesis cuantificada en el informe y registrar el commit base, el hardware, el SO y las versiones de Docker y BuildKit.
- Usar el mismo contexto, plataforma y código de partida para ambos Dockerfiles. Para cada repetición, medir la compilación base con `--no-cache` y registrar el tamaño de su imagen.
- Partir de esa compilación base, aplicar el mismo cambio de una línea a cada variante y medir la reconstrucción con caché. Restaurar la fuente antes de iniciar la siguiente repetición.
- Medir el arranque desde el inicio del contenedor hasta que Docker informe `healthy`, con PostgreSQL previamente saludable. Mantener el mismo criterio de salud en ambos escenarios y registrar fallos o tiempos de espera.

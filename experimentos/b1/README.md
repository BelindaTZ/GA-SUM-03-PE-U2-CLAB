# b1

**Responsable:** Juliana Emanuel Pino.

Crear scripts ejecutables y documentar comandos, versiones, preparación, condiciones y limpieza. Tamaño de imagen, build sin caché, reconstrucción con caché tras cambio de línea, arranque saludable. Mínimo 3 repeticiones por condición. Guardar CSV crudos en `data/b1/`. Formular hipótesis antes de ejecutar.

## Secuencia de medición

- Antes de ejecutar, escribir la hipótesis cuantificada en el informe y registrar el commit base, el hardware, el SO y las versiones de Docker y BuildKit.
- Usar el mismo contexto, plataforma y código de partida para ambos Dockerfiles. Para cada repetición, medir la compilación base con `--no-cache` y registrar el tamaño de su imagen.
- Partir de esa compilación base, aplicar el mismo cambio de una línea a cada variante y medir la reconstrucción con caché. Restaurar la fuente antes de iniciar la siguiente repetición.
- Medir el arranque desde el inicio del contenedor hasta que Docker informe `healthy`, con PostgreSQL previamente saludable. Mantener el mismo criterio de salud en ambos escenarios y registrar fallos o tiempos de espera.

## Medición de tamaño y compilación con y sin caché

Desde un clon limpio con Reservas, Maven Wrapper y ambos Dockerfiles disponibles y Docker en ejecución, ejecutar con Python 3. Ajustar la plataforma a la del experimento y conservarla para ambas variantes.

```powershell
py -3 experimentos/b1/medir_base.py --plataforma linux/amd64 --repeticiones 3
```

El script guarda un CSV nuevo en `data/b1/` en cada ejecución. Conserva las imágenes con etiquetas que comienzan por `clab-reservas-b1:` para poder inspeccionarlas. El script extrae el commit a un directorio temporal. Después de cada compilación base, agrega un comentario de una línea a ReservasApplication.java, reconstruye la misma variante con caché y restaura el archivo temporal. El comentario incluye un identificador por ejecución para que una reconstrucción anterior no aporte su capa de compilación. Si el archivo cambia de nombre, indica otro archivo Java de Reservas con --fuente. En esta ejecución, la columna de arranque queda vacía.

## Medición del arranque saludable

Para medir también el arranque, usa una red Docker con PostgreSQL ya iniciado y en estado healthy. Prepara un archivo local de variables de Reservas con RESERVAS_DB_URL, RESERVAS_DB_USER, RESERVAS_DB_PASSWORD y CLAB_JWT_SECRET_BASE64. La URL debe apuntar al nombre o alias de PostgreSQL en esa red. Sustituye los nombres del ejemplo por los de tu entorno.

```powershell
py -3 experimentos/b1/medir_base.py --plataforma linux/amd64 --red clab-red --postgres clab-db --archivo-env .env.b1
```

El script inicia un contenedor por repetición a partir de la imagen base, sin publicar puertos. Mide desde el comando de inicio hasta observar el estado healthy. Usa un plazo de 120 segundos por defecto, configurable con --espera-salud. Registra el tiempo en arranque_saludable_segundos o marca error_arranque si falla. Retira el contenedor de prueba al finalizar cada intento.

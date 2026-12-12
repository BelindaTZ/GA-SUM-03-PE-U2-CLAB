# juliana

**Responsable:** Juliana Emanuel Pino.

Agregar mínimo dos capturas propias reales: Imágenes y B1. Mostrar usuario, máquina, fecha y hora; no exponer secretos. Identificar comandos y contexto en bitácora. No fabricar ni editar evidencia.

## Análisis de B1

- [Captura del análisis preliminar en terminal](b1-analisis-terminal.png). Muestra la ejecución de `analizar.py` con el CSV `base-20261208-215539-591065.csv`, tres mediciones por variante, cero fallos y una reducción media de tamaño del 58,48 %. Incluye usuario, nombre del equipo y fecha y hora. La medición de arranque saludable queda pendiente.

## Tamaño de las imágenes de B1

- [Captura de Docker en terminal](b1-tamano-imagenes.png). El comando muestra 164 736 927 bytes para la imagen multietapa y 459 290 311 bytes para la imagen de una etapa. Ambos valores corresponden a la primera repetición del [CSV original del 10 de diciembre](../../data/b1/base-20261210-195723-363134.csv). La captura se tomó el 11 de diciembre de 2026 e incluye usuario, equipo y hora local.

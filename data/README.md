# data

**Responsable:** Todos; Humberto coordina verificación.

Generar `SHA256SUMS` a partir de CSV reales después de cada sesión de medición; conservar los archivos originales. Desde data/ en Bash: `find b1 b2 b3 -type f -name "*.csv" -print0 | sort -z | xargs -0 -r sha256sum > SHA256SUMS` y verificar con `sha256sum -c SHA256SUMS`. En Windows puede usarse Git Bash. No generar manifiesto vacío como evidencia.

"""Genera un resumen Markdown y un gráfico SVG con las mediciones de B1."""

import argparse
import csv
import html
import math
from pathlib import Path
from statistics import mean


VARIANTS = ("multietapa", "una_etapa")
LABELS = ("Multietapa", "Una etapa")
METRICS = (
    ("imagen_base_bytes", "Tamaño de imagen", "MiB", 1024**2),
    ("build_sin_cache_segundos", "Compilación sin caché", "s", 1),
    ("rebuild_con_cache_segundos", "Reconstrucción con caché", "s", 1),
    ("arranque_saludable_segundos", "Arranque saludable", "s", 1),
)


def read_measurements(path):
    measurements = {}
    commits = set()
    failed = 0
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {"commit_base", "variante", "repeticion", "estado"}
        required.update(metric[0] for metric in METRICS)
        if not required.issubset(reader.fieldnames or ()):
            raise ValueError("El CSV no tiene todas las columnas de B1.")
        for row in reader:
            variant, repetition = row["variante"], int(row["repeticion"])
            if variant not in VARIANTS or repetition < 1 or not row["commit_base"]:
                raise ValueError(f"Variante, repetición o commit inválido en línea {reader.line_num}.")
            key = (variant, repetition)
            if key in measurements:
                raise ValueError(f"Se repite la variante {variant} en la repetición {repetition}.")
            commits.add(row["commit_base"])
            values = {}
            for field, _, _, divisor in METRICS:
                if row[field]:
                    value = float(row[field]) / divisor
                    if not math.isfinite(value) or value < 0 or (field == METRICS[0][0] and value == 0):
                        raise ValueError(f"Valor inválido para {field} en línea {reader.line_num}.")
                    values[field] = value
            measurements[key] = values
            failed += row["estado"] != "ok"
    if len(commits) != 1:
        raise ValueError("Se necesita un CSV con datos de un solo commit.")
    return measurements, commits.pop(), failed


def summarize(measurements):
    samples = {
        variant: {
            field: [values[field] for (name, _), values in measurements.items()
                    if name == variant and field in values]
            for field, *_ in METRICS
        }
        for variant in VARIANTS
    }
    size = METRICS[0][0]
    reductions = []
    for (variant, repetition), values in sorted(measurements.items()):
        if variant == "multietapa":
            single = measurements.get(("una_etapa", repetition), {})
            if size in values and size in single:
                reductions.append((single[size] - values[size]) / single[size] * 100)
    return samples, reductions


def markdown(samples, reductions, commit, failed):
    lines = [
        "# Resultados de B1", "",
        f"Commit medido `{commit}`. Filas con algún fallo: {failed}.", "",
        "Cada celda muestra la media y el número de mediciones disponibles.", "",
        "| Métrica | Multietapa | Una etapa |", "| --- | ---: | ---: |",
    ]
    for field, label, unit, _ in METRICS:
        cells = []
        for variant in VARIANTS:
            values = samples[variant][field]
            cells.append(f"{mean(values):.3f} {unit} (n={len(values)})" if values else "Sin datos")
        lines.append(f"| {label} | {' | '.join(cells)} |")
    lines.extend(("", "## Reducción media de tamaño por pares", ""))
    if reductions:
        lines.append(f"{mean(reductions):.2f} % a partir de {len(reductions)} pares completos.")
    else:
        lines.append("Sin pares completos.")
    return "\n".join(lines) + "\n"


def chart(samples):
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="760" height="520" '
        'viewBox="0 0 760 520" font-family="sans-serif" fill="#172c3c">',
        '<title>Medias por variante del experimento B1</title>',
        '<rect width="760" height="520" fill="white"/>',
        '<text x="28" y="36" font-size="24" font-weight="bold">Experimento B1</text>',
    ]
    for index, (field, label, unit, _) in enumerate(METRICS):
        top = 70 + index * 110
        lines.append(f'<text x="28" y="{top}" font-size="17" font-weight="bold">'
                     f'{html.escape(label)} ({unit})</text>')
        series = [samples[variant][field] for variant in VARIANTS]
        means = [mean(values) if values else 0 for values in series]
        scale = max(means) or 1
        for offset, (name, values, average, color) in enumerate(
            zip(LABELS, series, means, ("#176780", "#a15723"))
        ):
            y = top + 15 + offset * 30
            detail = f"{average:.3g} (n={len(values)})" if values else "Sin datos"
            lines.append(f'<text x="28" y="{y + 15}" font-size="14">{name}</text>')
            lines.append(f'<rect x="140" y="{y}" width="{440 * average / scale:.2f}" '
                         f'height="19" fill="{color}"/>')
            lines.append(f'<text x="594" y="{y + 15}" font-size="14">{detail}</text>')
    return "\n".join((*lines, "</svg>")) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, help="CSV original generado por medir_base.py")
    parser.add_argument("--salida", type=Path, required=True)
    args = parser.parse_args()
    try:
        measurements, commit, failed = read_measurements(args.csv)
        samples, reductions = summarize(measurements)
        args.salida.mkdir(parents=True, exist_ok=True)
        outputs = {"resumen.md": markdown(samples, reductions, commit, failed),
                   "comparacion.svg": chart(samples)}
        for name in outputs:
            if (args.salida / name).resolve() == args.csv.resolve():
                raise ValueError("La salida no puede sobrescribir el CSV de entrada.")
        for name, content in outputs.items():
            (args.salida / name).write_text(content, encoding="utf-8")
    except (OSError, TypeError, ValueError) as error:
        parser.exit(1, f"Error al analizar B1: {error}\n")


if __name__ == "__main__":
    main()

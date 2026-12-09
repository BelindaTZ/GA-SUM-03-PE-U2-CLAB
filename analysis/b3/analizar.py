"""Valida las seis ejecuciones de B3 y genera tablas y figuras desde sus CSV."""

import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import platform
import statistics
import sys


REQUIRED_FILES = ("requests.csv", "summary.json", "environment.json")
COMMON_FIELDS = (
    "revision", "url", "requested_requests", "concurrency", "warmup_requests",
    "timeout_seconds", "expected_status", "upstream_header", "python", "system",
    "machine", "processor", "logical_cpus", "environment_details",
)
METRICS = ("mean_latency_ms", "p95_latency_ms", "requests_per_second", "error_percent")
EXPECTED_RUNS = {(replicas, repetition) for replicas in (1, 3) for repetition in (1, 2, 3)}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def number(value, name, minimum=0, integer=False):
    require(not isinstance(value, bool), name + ": valor booleano inesperado")
    try:
        result = int(value) if integer else float(value)
    except (ValueError, TypeError, OverflowError) as exc:
        raise ValueError(name + ": número inválido") from exc
    require(not integer or str(result) == str(value), name + ": se requiere un entero")
    require(math.isfinite(result) and result >= minimum, name + ": fuera de rango")
    return result


def timestamp(value):
    try:
        result = datetime.fromisoformat(value)
    except (ValueError, TypeError) as exc:
        raise ValueError("Fecha UTC inválida") from exc
    require(result.utcoffset() is not None and result.utcoffset().total_seconds() == 0,
            "Las fechas deben incluir zona UTC")
    return result


def read_json(path):
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    require(isinstance(value, dict), path.name + ": se requiere un objeto JSON")
    return value


def verify_files(folder):
    lines = (folder / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    checksums = {}
    for line in lines:
        parts = line.split("  ", 1)
        require(len(parts) == 2, "Formato inválido en SHA256SUMS")
        digest, name = parts
        require(name in REQUIRED_FILES and name not in checksums,
                "Nombre inesperado o duplicado en SHA256SUMS")
        actual = hashlib.sha256((folder / name).read_bytes()).hexdigest()
        require(actual == digest.lower(), "Integridad incorrecta: " + str(folder / name))
        checksums[name] = actual
    require(set(checksums) == set(REQUIRED_FILES), "SHA256SUMS incompleto")
    return checksums


def load_run(folder):
    checksums = verify_files(folder)
    environment = read_json(folder / "environment.json")
    summary = read_json(folder / "summary.json")
    for name in COMMON_FIELDS + ("replicas", "repetition", "started_at_utc", "finished_at_utc"):
        require(name in environment, "Falta metadato: " + name)
    replicas = number(environment["replicas"], "replicas", integer=True)
    repetition = number(environment["repetition"], "repetition", integer=True)
    require((replicas, repetition) in EXPECTED_RUNS, "Escenario o repetición no admitidos")
    count = number(environment["requested_requests"], "requested_requests", 500, True)
    clients = number(environment["concurrency"], "concurrency", 20, True)
    require(clients <= count, "Más clientes que solicitudes")
    number(environment["warmup_requests"], "warmup_requests", integer=True)
    require(number(environment["timeout_seconds"], "timeout_seconds") > 0, "Timeout nulo")
    require(environment["expected_status"] == 200, "El GET de B3 debe esperar HTTP 200")
    require(isinstance(environment["revision"], str) and environment["revision"].strip(), "Commit vacío")
    require(isinstance(environment["url"], str) and environment["url"].startswith(("http://", "https://")),
            "URL de lectura inválida")
    require(isinstance(environment["environment_details"], dict), "environment_details debe ser un objeto")
    start, finish = timestamp(environment["started_at_utc"]), timestamp(environment["finished_at_utc"])
    require(finish >= start, "Fin de ejecución anterior al inicio")
    require(summary.get("complete") is True, "Ejecución interrumpida o incompleta")
    require(summary.get("replicas") == replicas and summary.get("repetition") == repetition,
            "El resumen no corresponde al escenario")
    elapsed = number(summary.get("elapsed_seconds"), "elapsed_seconds")
    require(elapsed > 0, "Duración del lote nula")
    latencies, ids, upstreams, errors, missing = [], set(), {}, 0, 0
    with (folder / "requests.csv").open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        fields = {"request_id", "started_at_utc", "replicas", "repetition", "status_code",
                  "latency_ms", "response_bytes", "success", "error", "upstream", "revision"}
        require(reader.fieldnames is not None and set(reader.fieldnames) == fields
                and len(reader.fieldnames) == len(fields), "Columnas CSV incorrectas")
        for row in reader:
            require(None not in row and all(value is not None for value in row.values()), "Fila CSV incompleta")
            request_id = number(row["request_id"], "request_id", 1, True)
            require(request_id not in ids and request_id <= count, "ID duplicado o fuera de rango")
            ids.add(request_id)
            require(row["replicas"] == str(replicas) and row["repetition"] == str(repetition)
                    and row["revision"] == environment["revision"], "La fila no coincide con el escenario o commit")
            require(start <= timestamp(row["started_at_utc"]) <= finish, "Solicitud fuera del intervalo registrado")
            latencies.append(number(row["latency_ms"], "latency_ms"))
            number(row["response_bytes"], "response_bytes", integer=True)
            status = number(row["status_code"], "status_code", integer=True)
            require(status == 0 or 100 <= status <= 599, "Código HTTP inválido")
            require(row["success"] in ("True", "False"), "success debe ser True o False")
            success = row["success"] == "True"
            require(success == (status == 200 and not row["error"]), "Éxito incompatible con estado/error")
            require(status != 0 or bool(row["error"]), "Fallo de transporte sin error registrado")
            errors += not success
            upstream = row["upstream"].strip()
            require("," not in upstream, "Varias instancias en una cabecera; revisar reintentos del proxy")
            if upstream:
                upstreams[upstream] = upstreams.get(upstream, 0) + 1
            else:
                missing += 1
                require(not success, "Respuesta correcta sin identificación de instancia")
    require(len(ids) == count, "Número de solicitudes distinto del solicitado")
    require(len(upstreams) == replicas, "No se observa el número esperado de instancias: " + str(folder))
    ordered = sorted(latencies)
    metrics = {
        "mean_latency_ms": statistics.mean(latencies),
        "p95_latency_ms": ordered[math.ceil(0.95 * count) - 1],
        "requests_per_second": count / elapsed,
        "error_percent": 100 * errors / count,
    }
    require(summary.get("recorded_requests") == count and summary.get("errors") == errors,
            "Conteos del resumen incompatibles con el CSV")
    for name, calculated in metrics.items():
        reported = number(summary.get(name), name)
        require(math.isclose(reported, calculated, rel_tol=1e-9, abs_tol=1e-6),
                "Métrica del resumen incompatible con el CSV: " + name)
    require(summary.get("upstream_counts") == upstreams
            and summary.get("requests_with_upstream") == count - missing, "Conteo de instancias incorrecto")
    return {
        "replicas": replicas, "repetition": repetition, "requests": count,
        "elapsed_seconds": elapsed, "errors": errors, "missing_upstream": missing,
        **metrics, "environment": environment, "upstream_counts": upstreams,
        "source": str(folder), "checksums": checksums,
    }


def load_dataset(input_dir):
    root = input_dir.resolve()
    runs = []
    for path in sorted(root.rglob("requests.csv")):
        folder = path.parent.resolve()
        require(folder.is_relative_to(root), "Directorio de datos fuera de la raíz")
        for name in REQUIRED_FILES + ("SHA256SUMS",):
            require((folder / name).resolve().is_relative_to(root), "Archivo fuera de la raíz de datos")
        try:
            run = load_run(folder)
        except (ValueError, KeyError, OSError) as exc:
            raise ValueError(str(folder) + ": " + str(exc)) from exc
        run["source"] = folder.relative_to(root).as_posix()
        runs.append(run)
    keys = [(run["replicas"], run["repetition"]) for run in runs]
    require(len(keys) == len(set(keys)), "Escenario/repetición duplicados; revisar las ejecuciones conservadas")
    require(set(keys) == EXPECTED_RUNS, "Se requieren las seis ejecuciones completas: 1r/3r, repeticiones 1/2/3")
    runs.sort(key=lambda run: (run["replicas"], run["repetition"]))
    baseline = runs[0]["environment"]
    for run in runs[1:]:
        for name in COMMON_FIELDS:
            require(run["environment"][name] == baseline[name], "Condiciones distintas entre ejecuciones: " + name)
    return runs


def aggregate(runs):
    groups = []
    for replicas in (1, 3):
        group = {"replicas": replicas, "repetitions": 3}
        for metric in METRICS:
            values = [run[metric] for run in runs if run["replicas"] == replicas]
            group.update({metric + "_median": statistics.median(values),
                          metric + "_min": min(values), metric + "_max": max(values)})
        groups.append(group)
    return groups


def evaluate(runs, groups):
    baseline, scaled = groups
    rate = baseline["requests_per_second_median"]
    p95 = baseline["p95_latency_ms_median"]
    throughput_change = 100 * (scaled["requests_per_second_median"] / rate - 1) if rate else None
    p95_reduction = 100 * (1 - scaled["p95_latency_ms_median"] / p95) if p95 else None
    evaluable = throughput_change is not None and p95_reduction is not None
    error_ok = all(run["error_percent"] <= 1 for run in runs)
    return {
        "throughput_increase_percent": throughput_change,
        "p95_reduction_percent": p95_reduction,
        "all_runs_error_at_most_1_percent": error_ok,
        "hypothesis_met": (throughput_change >= 20 - 1e-9 and p95_reduction >= 10 - 1e-9 and error_ok)
        if evaluable else None,
        "thresholds": {"throughput_increase_percent": 20, "p95_reduction_percent": 10,
                       "maximum_error_percent_each_run": 1},
        "aggregation": "Mediana de cada métrica sobre tres repeticiones por escenario, sin agrupar sus latencias",
    }


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def write_tables(output, runs, groups, evaluation):
    columns = ("replicas", "repetition", "requests", "mean_latency_ms", "p95_latency_ms",
               "requests_per_second", "error_percent", "errors", "elapsed_seconds", "missing_upstream")
    write_csv(output / "por_ejecucion.csv", [{key: run[key] for key in columns} for run in runs])
    write_csv(output / "por_escenario.csv", groups)
    distribution = []
    for run in runs:
        for backend, count in sorted(run["upstream_counts"].items()):
            distribution.append({"replicas": run["replicas"], "repetition": run["repetition"],
                                 "backend": backend, "requests": count, "percent": 100 * count / run["requests"]})
        if run["missing_upstream"]:
            distribution.append({"replicas": run["replicas"], "repetition": run["repetition"],
                                 "backend": "", "requests": run["missing_upstream"],
                                 "percent": 100 * run["missing_upstream"] / run["requests"]})
    write_csv(output / "distribucion.csv", distribution)
    for filename, items, median in (("tabla_ejecuciones.tex", runs, False), ("tabla_escenarios.tex", groups, True)):
        lines = [r"\begin{center}", r"\small", r"\begin{tabular}{rrrrrr}", r"\toprule",
                 (r"Réplicas & Repetición & Media (ms) & p95 (ms) & Solic./s & Error (\%) \\") if not median
                 else r"Réplicas & Repeticiones & Media (ms) & p95 (ms) & Solic./s & Error (\%) \\", r"\midrule"]
        for item in items:
            suffix = "_median" if median else ""
            values = [str(item["replicas"]), str(item["repetitions"] if median else item["repetition"])]
            values += [f'{item[metric + suffix]:.3f}' for metric in METRICS]
            lines.append(" & ".join(values) + r" \\")
        lines += [r"\bottomrule", r"\end{tabular}", r"\end{center}"]
        (output / filename).write_text("\n".join(lines) + "\n", encoding="utf-8")
    result = evaluation["hypothesis_met"]
    if result is None:
        text = "La hipótesis no es evaluable: una métrica de referencia tiene valor cero."
    else:
        text = (
            f'El rendimiento mediano cambió {evaluation["throughput_increase_percent"]:.2f}\\,\\% '
            f'y la reducción del p95 mediano fue {evaluation["p95_reduction_percent"]:.2f}\\,\\%. '
            + ("Todas las ejecuciones tuvieron como máximo 1\\,\\% de errores. "
               if evaluation["all_runs_error_at_most_1_percent"]
               else "Al menos una ejecución superó el 1\\,\\% de errores. ")
            + ("Se cumplieron los tres umbrales de la hipótesis."
               if result else "No se cumplieron simultáneamente los tres umbrales de la hipótesis.")
        )
    (output / "hipotesis.tex").write_text(text + "\n", encoding="utf-8")
    write_json(output / "comparacion.json", evaluation)


def plot_figures(output, runs, groups):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.titleweight": "bold", "savefig.dpi": 180})
    colors = ("#315A86", "#16817A", "#BF8637", "#64748B")

    def metric_plot(ax, metric, title, unit):
        medians = [group[metric + "_median"] for group in groups]
        low = [value - group[metric + "_min"] for value, group in zip(medians, groups)]
        high = [group[metric + "_max"] - value for value, group in zip(medians, groups)]
        ax.bar([0, 1], medians, color=colors[:2], width=0.5, alpha=0.8,
               yerr=[low, high], capsize=5, zorder=2)
        for position, replicas in enumerate((1, 3)):
            values = [run[metric] for run in runs if run["replicas"] == replicas]
            ax.scatter([position - .07, position, position + .07], values, color="#172B3A", s=22, zorder=3)
        ax.set_xticks([0, 1], ["1 réplica", "3 réplicas"])
        ax.set(title=title, ylabel=unit, ylim=(0, None))
        ax.grid(axis="y", alpha=0.2, zorder=0)
        ax.set_axisbelow(True)

    def save(fig, name):
        fig.savefig(output / (name + ".png"), bbox_inches="tight")
        fig.savefig(output / (name + ".pdf"), bbox_inches="tight")
        plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(9, 3.8), layout="constrained")
    metric_plot(axes[0], "mean_latency_ms", "Latencia media", "Milisegundos")
    metric_plot(axes[1], "p95_latency_ms", "Percentil 95", "Milisegundos")
    fig.suptitle("B3: latencia por escenario")
    save(fig, "latencias")
    for metric, title, unit, name in (("requests_per_second", "B3: rendimiento", "Solicitudes/s", "rendimiento"),
                                      ("error_percent", "B3: solicitudes fallidas", "Porcentaje de errores", "errores")):
        fig, ax = plt.subplots(figsize=(6.8, 4), layout="constrained")
        metric_plot(ax, metric, title, unit)
        if metric == "error_percent":
            ax.axhline(1, color="#AD3B36", linestyle="--", label="Umbral por ejecución: 1 %")
            ax.set_ylim(0, max(1.2, max(run["error_percent"] for run in runs) * 1.2))
            ax.legend(fontsize=8)
        save(fig, name)
    fig, ax = plt.subplots(figsize=(8.4, 4), layout="constrained")
    bottom = [0.] * len(runs)
    for index in range(4):
        heights = []
        for run in runs:
            counts = [count for _, count in sorted(run["upstream_counts"].items())]
            count = run["missing_upstream"] if index == 3 else (counts[index] if index < len(counts) else 0)
            heights.append(100 * count / run["requests"])
        ax.bar(range(6), heights, bottom=bottom, color=colors[index],
               label="Sin cabecera" if index == 3 else f"Instancia {index + 1}")
        bottom = [a + b for a, b in zip(bottom, heights)]
    ax.set_xticks(range(6), [f'{run["replicas"]}r-r{run["repetition"]}' for run in runs])
    ax.set(title="B3: distribución de solicitudes", ylabel="Solicitudes (%)", ylim=(0, 105))
    ax.legend(loc="upper center", bbox_to_anchor=(.5, -.12), ncols=4, fontsize=8)
    save(fig, "distribucion")
    return matplotlib.__version__


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("data/b3"))
    parser.add_argument("--output", type=Path, default=Path("analysis/b3/resultados"))
    parser.add_argument("--validate-only", action="store_true", help="Validar sin generar archivos")
    args = parser.parse_args(argv)
    try:
        runs = load_dataset(args.input)
        if args.validate_only:
            print("Validación correcta: seis ejecuciones completas, íntegras y comparables.")
            return 0
        input_path, output_path = args.input.resolve(), args.output.resolve()
        require(not output_path.is_relative_to(input_path), "La salida debe estar fuera de los datos crudos")
        require(not output_path.exists(), "La salida ya existe; conservarla y elegir otro directorio")
        groups = aggregate(runs)
        evaluation = evaluate(runs, groups)
        # Comprobar la dependencia antes de crear salidas parciales.
        import matplotlib
        output_path.mkdir(parents=True, exist_ok=False)
        write_tables(output_path, runs, groups, evaluation)
        version = plot_figures(output_path, runs, groups)
        write_json(output_path / "validacion.json", {
            "analyzed_at_utc": datetime.now(timezone.utc).isoformat(),
            "analysis_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "python": platform.python_version(), "matplotlib": version,
            "common_conditions": {key: runs[0]["environment"][key] for key in COMMON_FIELDS},
            "runs": [{key: run[key] for key in ("source", "replicas", "repetition", "checksums")}
                     for run in runs],
        })
        checksums = [hashlib.sha256(path.read_bytes()).hexdigest() + "  " + path.name
                     for path in sorted(output_path.iterdir()) if path.is_file()]
        (output_path / "SHA256SUMS").write_text("\n".join(checksums) + "\n", encoding="utf-8")
        print("Seis ejecuciones analizadas. Resultados: " + str(output_path))
        print("Hipótesis cumplida: " + str(evaluation["hypothesis_met"]))
        return 0
    except (ValueError, KeyError, OSError, ImportError, csv.Error) as exc:
        print("No se completó el análisis: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

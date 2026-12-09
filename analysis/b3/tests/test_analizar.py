"""Datos artificiales temporales para verificar software, no resultados de CLAB."""

from contextlib import redirect_stdout, redirect_stderr
import csv
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest


SPEC = importlib.util.spec_from_file_location("analizar", Path(__file__).parents[1] / "analizar.py")
analizar = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(analizar)


def save_json(path, value):
    path.write_text(json.dumps(value), encoding="utf-8")


def checksum(folder):
    lines = [hashlib.sha256((folder / name).read_bytes()).hexdigest() + "  " + name
             for name in analizar.REQUIRED_FILES]
    (folder / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="ascii")


def fixture(folder, replicas, repetition):
    folder.mkdir(parents=True)
    multiplier = 1 if replicas == 1 else .5
    elapsed = 2 if replicas == 1 else 1.5
    fields = ["request_id", "started_at_utc", "replicas", "repetition", "status_code",
              "latency_ms", "response_bytes", "success", "error", "upstream", "revision"]
    counts = {}
    with (folder / "requests.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for number in range(1, 501):
            backend = "technical-fixture-" + str(number % replicas + 1)
            counts[backend] = counts.get(backend, 0) + 1
            writer.writerow(dict(zip(fields, [
                number, "2026-01-01T00:00:01+00:00", replicas, repetition, 200,
                number * multiplier, 10, True, "", backend, "technical-fixture",
            ])))
    save_json(folder / "environment.json", {
        "replicas": replicas, "repetition": repetition, "revision": "technical-fixture",
        "url": "http://127.0.0.1/technical-fixture", "requested_requests": 500,
        "concurrency": 20, "warmup_requests": 20, "timeout_seconds": 10,
        "expected_status": 200, "upstream_header": "X-B3-Upstream", "python": "test",
        "system": "technical-fixture", "machine": "technical-fixture", "processor": "test",
        "logical_cpus": 4, "environment_details": {"test_only": True},
        "started_at_utc": "2026-01-01T00:00:00+00:00",
        "finished_at_utc": "2026-01-01T00:00:05+00:00",
    })
    save_json(folder / "summary.json", {
        "complete": True, "replicas": replicas, "repetition": repetition,
        "recorded_requests": 500, "errors": 0, "mean_latency_ms": 250.5 * multiplier,
        "p95_latency_ms": 475 * multiplier, "requests_per_second": 500 / elapsed,
        "error_percent": 0, "elapsed_seconds": elapsed,
        "requests_with_upstream": 500, "upstream_counts": counts,
    })
    checksum(folder)


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.data = self.root / "data"
        for replicas in (1, 3):
            for repetition in (1, 2, 3):
                fixture(self.data / f"{replicas}r-r{repetition}", replicas, repetition)
        self.run = self.data / "3r-r1"

    def tearDown(self):
        self.temp.cleanup()

    def update_json(self, name, key, value):
        path = self.run / name
        data = json.loads(path.read_text())
        data[key] = value
        save_json(path, data)
        checksum(self.run)

    def update_csv(self, transform):
        path = self.run / "requests.csv"
        with path.open(newline="", encoding="utf-8") as stream:
            reader = csv.DictReader(stream)
            fields, rows = reader.fieldnames, list(reader)
        transform(rows)
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        checksum(self.run)

    def test_recalculates_metrics_and_checks_hypothesis(self):
        runs = analizar.load_dataset(self.data)
        self.assertEqual(len(runs), 6)
        self.assertEqual(runs[0]["mean_latency_ms"], 250.5)
        self.assertEqual(runs[0]["p95_latency_ms"], 475)
        self.assertEqual(runs[3]["p95_latency_ms"], 237.5)
        groups = analizar.aggregate(runs)
        result = analizar.evaluate(runs, groups)
        self.assertAlmostEqual(result["throughput_increase_percent"], 100 / 3)
        self.assertEqual(result["p95_reduction_percent"], 50)
        self.assertTrue(result["hypothesis_met"])

    def test_rejects_changed_raw_file_without_updating_hash(self):
        with (self.run / "requests.csv").open("a") as stream:
            stream.write("altered\n")
        with self.assertRaisesRegex(ValueError, "Integridad"):
            analizar.load_dataset(self.data)

    def test_requires_six_runs(self):
        # Solo se retira del directorio temporal de esta prueba.
        (self.run / "requests.csv").unlink()
        with self.assertRaisesRegex(ValueError, "seis ejecuciones"):
            analizar.load_dataset(self.data)

    def test_rejects_duplicate_runs(self):
        shutil.copytree(self.run, self.data / "duplicate")
        with self.assertRaisesRegex(ValueError, "duplicados"):
            analizar.load_dataset(self.data)

    def test_rejects_incomplete_run_even_with_valid_hashes(self):
        self.update_json("summary.json", "complete", False)
        with self.assertRaisesRegex(ValueError, "incompleta"):
            analizar.load_dataset(self.data)

    def test_rejects_incomparable_conditions(self):
        self.update_json("environment.json", "concurrency", 21)
        with self.assertRaisesRegex(ValueError, "Condiciones distintas.*concurrency"):
            analizar.load_dataset(self.data)

    def test_rejects_summary_metric_inconsistent_with_csv(self):
        self.update_json("summary.json", "p95_latency_ms", 1)
        with self.assertRaisesRegex(ValueError, "incompatible.*p95"):
            analizar.load_dataset(self.data)

    def test_rejects_nonfinite_latency_even_with_valid_hash(self):
        self.update_csv(lambda rows: rows[0].update(latency_ms="NaN"))
        with self.assertRaisesRegex(ValueError, "fuera de rango"):
            analizar.load_dataset(self.data)

    def test_rejects_duplicate_request_id(self):
        self.update_csv(lambda rows: rows[0].update(request_id=rows[1]["request_id"]))
        with self.assertRaisesRegex(ValueError, "ID duplicado"):
            analizar.load_dataset(self.data)

    def test_rejects_unverified_distribution(self):
        self.update_csv(lambda rows: [row.update(upstream="one-instance") for row in rows])
        with self.assertRaisesRegex(ValueError, "número esperado de instancias"):
            analizar.load_dataset(self.data)

    def test_error_limit_applies_to_every_run_not_only_median(self):
        runs = analizar.load_dataset(self.data)
        runs[0]["error_percent"] = 2
        result = analizar.evaluate(runs, analizar.aggregate(runs))
        self.assertFalse(result["hypothesis_met"])
        runs[0]["error_percent"] = 0
        for run in runs:
            if run["replicas"] == 1:
                run["p95_latency_ms"] = 0
        self.assertIsNone(analizar.evaluate(runs, analizar.aggregate(runs))["hypothesis_met"])

    def test_generates_tables_and_figures_without_changing_sources(self):
        before = {path: path.read_bytes() for path in self.data.rglob('*') if path.is_file()}
        output = self.root / "output"
        with redirect_stdout(io.StringIO()):
            self.assertEqual(analizar.main(["--input", str(self.data), "--output", str(output)]), 0)
        for name in ["latencias", "rendimiento", "errores", "distribucion"]:
            for suffix in ("png", "pdf"):
                self.assertGreater((output / f"{name}.{suffix}").stat().st_size, 1000)
        for line in (output / "SHA256SUMS").read_text().splitlines():
            digest, name = line.split('  ', 1)
            self.assertEqual(digest, hashlib.sha256((output / name).read_bytes()).hexdigest())
        self.assertEqual(before, {path: path.read_bytes() for path in before})
        with (output / "por_ejecucion.csv").open(newline="", encoding="utf-8") as stream:
            self.assertEqual(len(list(csv.DictReader(stream))), 6)
        with redirect_stderr(io.StringIO()):
            self.assertEqual(analizar.main(["--input", str(self.data), "--output", str(output)]), 2)

    def test_validation_only_and_missing_data_create_no_output(self):
        output = self.root / "output"
        with redirect_stdout(io.StringIO()):
            self.assertEqual(analizar.main(["--input", str(self.data), "--output", str(output), "--validate-only"]), 0)
        self.assertFalse(output.exists())
        with redirect_stderr(io.StringIO()):
            self.assertEqual(analizar.main(["--input", str(self.root / "missing"), "--output", str(output)]), 2)
        self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()

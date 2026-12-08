"""Verificación técnica local; no genera resultados del experimento CLAB."""

from contextlib import redirect_stdout, redirect_stderr
import csv
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
import threading
import time
import unittest
from unittest.mock import patch


SPEC = importlib.util.spec_from_file_location("carga", Path(__file__).parents[1] / "carga.py")
carga = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(carga)


class LocalServer(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 64


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass

    def do_GET(self):
        with self.server.lock:
            self.server.count += 1
            number = self.server.count
            self.server.active += 1
            self.server.max_active = max(self.server.max_active, self.server.active)
            self.server.valid_auth &= self.headers.get("Authorization") == "Bearer technical-test-token"
        try:
            time.sleep(0.2 if self.path == "/slow" else 0.005)
            fails = self.server.fail_every and number % self.server.fail_every == 0
            status = 401 if self.path == "/unauthorized" else (503 if fails else 200)
            body = b'{"test":true}'
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-B3-Upstream", "fixture-" + str(number % 3))
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            self.close_connection = True
        finally:
            with self.server.lock:
                self.server.active -= 1


class LoadTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.output = Path(self.temp.name) / "run"
        self.server = LocalServer(("127.0.0.1", 0), Handler)
        self.server.lock = threading.Lock()
        self.server.count = self.server.active = self.server.max_active = 0
        self.server.valid_auth = True
        self.server.fail_every = 10
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = "http://127.0.0.1:" + str(self.server.server_port)

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.temp.cleanup()

    def arguments(self, path="/read"):
        return [
            "--url", self.url + path, "--replicas", "3", "--repetition", "1",
            "--warmup", "0", "--revision", "technical-fixture",
            "--output", str(self.output),
        ]

    def test_500_requests_concurrency_auth_errors_and_integrity(self):
        with patch.dict(os.environ, {"B3_TOKEN": "technical-test-token"}), redirect_stdout(io.StringIO()):
            code = carga.main(self.arguments())
        self.assertEqual(code, 1)  # Se conservaron también las respuestas 503.
        with (self.output / "requests.csv").open(newline="", encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 500)
        self.assertEqual({int(row["request_id"]) for row in rows}, set(range(1, 501)))
        self.assertEqual(sum(row["status_code"] == "503" for row in rows), 50)
        self.assertTrue(self.server.valid_auth)
        self.assertGreater(self.server.max_active, 1)
        self.assertLessEqual(self.server.max_active, 20)
        summary = json.loads((self.output / "summary.json").read_text(encoding="utf-8"))
        self.assertTrue(summary["complete"])
        self.assertEqual(summary["errors"], 50)
        self.assertEqual(summary["error_percent"], 10)
        self.assertEqual(summary["requests_with_upstream"], 500)
        self.assertEqual(len(summary["upstream_counts"]), 3)
        self.assertGreater(summary["requests_per_second"], 0)
        for line in (self.output / "SHA256SUMS").read_text().splitlines():
            expected, filename = line.split("  ", 1)
            contents = (self.output / filename).read_bytes()
            self.assertEqual(expected, hashlib.sha256(contents).hexdigest())
            self.assertNotIn(b"technical-test-token", contents)

    def test_failed_warmup_does_not_start_measurement(self):
        arguments = self.arguments("/unauthorized") + ["--warmup", "1"]
        with patch.dict(os.environ, {"B3_TOKEN": "technical-test-token"}), redirect_stdout(io.StringIO()):
            self.assertEqual(carga.main(arguments), 2)
        self.assertEqual(self.server.count, 1)
        self.assertFalse(self.output.exists())

    def test_successful_batch_returns_zero(self):
        self.server.fail_every = 0
        with patch.dict(os.environ, {"B3_TOKEN": "technical-test-token"}), redirect_stdout(io.StringIO()):
            self.assertEqual(carga.main(self.arguments()), 0)
        summary = json.loads((self.output / "summary.json").read_text(encoding="utf-8"))
        self.assertTrue(summary["complete"])
        self.assertEqual(summary["recorded_requests"], 500)
        self.assertEqual(summary["errors"], 0)

    def test_socket_timeout_is_recorded_without_retry(self):
        client = carga.HttpClient(self.url + "/slow", "technical-test-token", 0.05, 200, "X-B3-Upstream")
        try:
            row = client.request(1)
        finally:
            client.close()
        self.assertFalse(row["success"])
        self.assertEqual(row["status_code"], 0)
        self.assertEqual(row["error"], "TimeoutError")
        self.assertEqual(self.server.count, 1)

    def test_existing_output_is_never_overwritten(self):
        self.output.mkdir()
        marker = self.output / "original.csv"
        marker.write_bytes(b"original")
        with patch.dict(os.environ, {"B3_TOKEN": "technical-test-token"}), redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                carga.main(self.arguments())
        self.assertEqual(marker.read_bytes(), b"original")
        self.assertEqual(self.server.count, 0)

    def test_missing_token_is_rejected(self):
        with patch.dict(os.environ, {"B3_TOKEN": ""}), redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                carga.main(self.arguments())
        self.assertFalse(self.output.exists())
        self.assertEqual(self.server.count, 0)


class MetricsTests(unittest.TestCase):
    def test_nearest_rank_p95_includes_failures(self):
        rows = [
            {"latency_ms": number, "success": number <= 90, "upstream": ""}
            for number in range(1, 101)
        ]
        result = carga.summarize(rows, 2)
        self.assertEqual(result["mean_latency_ms"], 50.5)
        self.assertEqual(result["p95_latency_ms"], 95)
        self.assertEqual(result["requests_per_second"], 50)
        self.assertEqual(result["error_percent"], 10)


if __name__ == "__main__":
    unittest.main()

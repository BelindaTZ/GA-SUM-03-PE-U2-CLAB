"""Ejecuta una condición de B3 y conserva las mediciones HTTP originales."""

import argparse
import csv
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import http.client
import json
import math
import os
from pathlib import Path
import platform
import statistics
import subprocess
import threading
import time
from urllib.parse import urlsplit


FIELDS = (
    "request_id", "started_at_utc", "replicas", "repetition", "status_code",
    "latency_ms", "response_bytes", "success", "error", "upstream", "revision",
)


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def summarize(rows, elapsed_seconds):
    latencies = sorted(float(row["latency_ms"]) for row in rows)
    errors = sum(not row["success"] for row in rows)
    upstreams = {}
    for row in rows:
        if row["upstream"]:
            upstreams[row["upstream"]] = upstreams.get(row["upstream"], 0) + 1
    return {
        "recorded_requests": len(rows),
        "mean_latency_ms": statistics.mean(latencies) if latencies else None,
        "p95_latency_ms": latencies[math.ceil(0.95 * len(latencies)) - 1] if latencies else None,
        "elapsed_seconds": elapsed_seconds,
        "requests_per_second": len(rows) / elapsed_seconds if elapsed_seconds > 0 else None,
        "errors": errors,
        "error_percent": 100 * errors / len(rows) if rows else None,
        "requests_with_upstream": sum(upstreams.values()),
        "upstream_counts": upstreams,
    }


class HttpClient:
    def __init__(self, url, token, timeout, expected_status, upstream_header):
        self.url = urlsplit(url)
        self.path = self.url.path or "/"
        if self.url.query:
            self.path += "?" + self.url.query
        self.token = token
        self.timeout = timeout
        self.expected_status = expected_status
        self.upstream_header = upstream_header
        self.local = threading.local()
        self.connections = []
        self.lock = threading.Lock()

    def connection(self):
        if not hasattr(self.local, "connection"):
            cls = http.client.HTTPSConnection if self.url.scheme == "https" else http.client.HTTPConnection
            self.local.connection = cls(self.url.hostname, self.url.port, timeout=self.timeout)
            with self.lock:
                self.connections.append(self.local.connection)
        return self.local.connection

    def request(self, request_id):
        started_at = utc_now()
        start = time.perf_counter()
        status, size, error, upstream = 0, 0, "", ""
        connection = self.connection()
        try:
            connection.request("GET", self.path, headers={
                "Authorization": "Bearer " + self.token,
                "Accept": "application/json",
                "User-Agent": "CLAB-B3/1.0",
            })
            response = connection.getresponse()
            status = response.status
            upstream = response.getheader(self.upstream_header, "")
            while chunk := response.read(65536):
                size += len(chunk)
            if status != self.expected_status:
                error = "unexpected_http_status"
        except (OSError, http.client.HTTPException) as exc:
            # Solo el tipo de excepción: no guardar JWT ni cuerpos de respuesta.
            error = type(exc).__name__
            connection.close()
        return {
            "request_id": request_id,
            "started_at_utc": started_at,
            "status_code": status,
            "latency_ms": round((time.perf_counter() - start) * 1000, 6),
            "response_bytes": size,
            "success": not error,
            "error": error,
            "upstream": upstream,
        }

    def close(self):
        for connection in self.connections:
            connection.close()


def git_revision():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], stderr=subprocess.DEVNULL, text=True
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True, help="GET de lectura a través del balanceador")
    parser.add_argument("--replicas", required=True, type=int, choices=(1, 3))
    parser.add_argument("--repetition", required=True, type=int, choices=(1, 2, 3))
    parser.add_argument("--requests", type=int, default=500)
    parser.add_argument("--concurrency", type=int, default=20)
    parser.add_argument("--warmup", type=int, default=20)
    parser.add_argument("--timeout", type=float, default=10)
    parser.add_argument("--expected-status", type=int, default=200)
    parser.add_argument("--upstream-header", default="X-B3-Upstream")
    parser.add_argument("--revision", help="Commit integrado; se detecta con git si se omite")
    parser.add_argument("--environment-file", type=Path, help="JSON local con hardware y versiones")
    parser.add_argument("--output", required=True, type=Path, help="Directorio nuevo para esta ejecución")
    args = parser.parse_args(argv)
    if args.requests < 500 or args.concurrency < 20 or args.concurrency > args.requests:
        parser.error("B3 requiere al menos 500 solicitudes y 20 clientes; clientes <= solicitudes")
    if args.warmup < 0 or not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("warmup debe ser >= 0 y timeout debe ser positivo y finito")
    if not 100 <= args.expected_status <= 599:
        parser.error("expected-status debe ser un código HTTP válido")
    token = os.environ.get("B3_TOKEN", "").strip()
    if not token or any(char in token for char in "\r\n"):
        parser.error("Define B3_TOKEN con un JWT local válido, sin saltos de línea")
    try:
        url = urlsplit(args.url)
        url.port  # Validar también el rango del puerto.
        args.url.encode("ascii")
        if (url.scheme not in ("http", "https") or not url.hostname or url.username
                or url.password or url.fragment or any(c in args.url for c in "\r\n")):
            raise ValueError()
    except (ValueError, UnicodeEncodeError):
        parser.error("La URL debe ser HTTP(S), sin credenciales, fragmentos ni saltos de línea")
    revision = args.revision or git_revision()
    if not revision:
        parser.error("Ejecuta desde el clon integrado o indica su commit con --revision")
    environment = {}
    if args.environment_file:
        try:
            environment = json.loads(args.environment_file.read_text(encoding="utf-8-sig"))
            if not isinstance(environment, dict):
                raise ValueError("Debe ser un objeto JSON")
        except (OSError, ValueError) as exc:
            parser.error("No se puede leer el JSON de entorno: " + str(exc))
    if args.output.exists():
        parser.error("El directorio de salida ya existe; elige otro para conservar los originales")

    client = HttpClient(args.url, token, args.timeout, args.expected_status, args.upstream_header)
    rows, complete = [], False
    started_at = utc_now()
    try:
        # Calentamiento secuencial, excluido de las métricas y del CSV medido.
        for number in range(args.warmup):
            if not client.request(number + 1)["success"]:
                print("Calentamiento fallido. Revisa endpoint, JWT y salud; no se inició la medición.")
                return 2
        args.output.mkdir(parents=True, exist_ok=False)
        csv_path = args.output / "requests.csv"
        start = time.perf_counter()
        try:
            with csv_path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=FIELDS)
                writer.writeheader()
                with ThreadPoolExecutor(max_workers=args.concurrency) as executor:
                    futures = [executor.submit(client.request, i + 1) for i in range(args.requests)]
                    try:
                        for future in as_completed(futures):
                            row = future.result()
                            row.update(replicas=args.replicas, repetition=args.repetition, revision=revision)
                            writer.writerow(row)
                            rows.append(row)
                    finally:
                        for future in futures:
                            future.cancel()
            complete = len(rows) == args.requests
        finally:
            elapsed = time.perf_counter() - start
            summary = summarize(rows, elapsed)
            summary.update(complete=complete, replicas=args.replicas, repetition=args.repetition)
            write_json(args.output / "summary.json", summary)
            write_json(args.output / "environment.json", {
                "started_at_utc": started_at,
                "finished_at_utc": utc_now(),
                "url": args.url,
                "revision": revision,
                "replicas": args.replicas,
                "repetition": args.repetition,
                "requested_requests": args.requests,
                "concurrency": args.concurrency,
                "warmup_requests": args.warmup,
                "timeout_seconds": args.timeout,
                "expected_status": args.expected_status,
                "upstream_header": args.upstream_header,
                "python": platform.python_version(),
                "system": platform.platform(),
                "machine": platform.node(),
                "processor": platform.processor(),
                "logical_cpus": os.cpu_count(),
                "environment_details": environment,
                "timing": "HTTP request through complete response body; no queue time; no retries",
                "p95_method": "nearest rank, ceil(0.95 * n), including failed requests",
                "throughput_method": "completed requests / measured batch wall time",
            })
            filenames = ("requests.csv", "summary.json", "environment.json")
            checksums = [
                hashlib.sha256((args.output / name).read_bytes()).hexdigest() + "  " + name
                for name in filenames
            ]
            (args.output / "SHA256SUMS").write_text("\n".join(checksums) + "\n", encoding="ascii")
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        print("Archivos guardados en: " + str(args.output.resolve()))
        # Los errores medidos se conservan, pero el código de salida permite detectarlos.
        return 0 if complete and summary["errors"] == 0 else 1
    finally:
        client.close()


if __name__ == "__main__":
    raise SystemExit(main())

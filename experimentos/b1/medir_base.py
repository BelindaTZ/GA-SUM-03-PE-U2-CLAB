"""Mide tamaño, tiempos de construcción y arranque saludable para B1."""

import argparse
import csv
import io
import shutil
import subprocess
import tempfile
import time
import zipfile
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SERVICE = Path("src/servicio-reservas")
VARIANTS = {
    "multietapa": SERVICE / "Dockerfile",
    "una_etapa": SERVICE / "Dockerfile.single-stage",
}
FIELDS = (
    "fecha_hora", "commit_base", "variante", "repeticion",
    "imagen_base_bytes", "build_sin_cache_segundos",
    "rebuild_con_cache_segundos", "arranque_saludable_segundos", "estado",
)


def run(*args, capture=False, cwd=ROOT):
    result = subprocess.run(
        args, cwd=cwd, check=True, text=True, stdout=subprocess.PIPE if capture else None
    )
    return result.stdout.strip() if capture else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plataforma", required=True, help="Por ejemplo, linux/amd64")
    parser.add_argument("--repeticiones", type=int, default=3)
    parser.add_argument(
        "--fuente", type=Path,
        default=SERVICE / "src/main/java/com/clab/reservas/E2Configuration.java",
        help="Archivo Java de prueba, relativo a la raíz del repositorio.",
    )
    parser.add_argument("--red", help="Red Docker compartida con PostgreSQL.")
    parser.add_argument("--postgres", help="Nombre o ID del contenedor PostgreSQL.")
    parser.add_argument("--archivo-env", type=Path, help="Variables locales de Reservas.")
    parser.add_argument("--espera-salud", type=int, default=120, metavar="SEGUNDOS")
    options = parser.parse_args()
    startup_inputs = (options.red, options.postgres, options.archivo_env)
    if any(startup_inputs) and not all(startup_inputs):
        parser.error("Para medir el arranque, indica --red, --postgres y --archivo-env.")
    if options.espera_salud < 1:
        parser.error("--espera-salud debe ser mayor que cero.")
    if options.archivo_env and not options.archivo_env.is_file():
        parser.error("No se encontró el archivo de variables de Reservas.")
    if (options.fuente.is_absolute() or ".." in options.fuente.parts
            or not options.fuente.is_relative_to(SERVICE / "src/main/java")
            or options.fuente.suffix != ".java"):
        parser.error("--fuente debe apuntar a un archivo Java bajo src/main/java de Reservas.")
    if options.repeticiones < 3:
        parser.error("B1 requiere al menos tres repeticiones por variante.")
    for path in ("pom.xml", "mvnw", SERVICE / "pom.xml", options.fuente, *VARIANTS.values()):
        if not (ROOT / path).is_file():
            parser.error(f"Falta el archivo requerido {path}.")
    if not shutil.which("docker"):
        parser.error("El comando docker debe estar disponible.")
    if run("git", "status", "--porcelain", capture=True):
        parser.error("Usa un clon limpio para que el commit identifique el código medido.")
    commit = run("git", "rev-parse", "HEAD", capture=True)
    run("docker", "info", "--format", "{{.ServerVersion}}")

    session = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    output = ROOT / "data" / "b1" / f"base-{session}.csv"
    archive = subprocess.check_output(["git", "archive", "--format=zip", commit], cwd=ROOT)
    with tempfile.TemporaryDirectory(prefix="clab-b1-") as temporary:
        context = Path(temporary)
        with zipfile.ZipFile(io.BytesIO(archive)) as snapshot:
            snapshot.extractall(context)
        java_file = context / options.fuente
        original = java_file.read_bytes()
        failed = measure(options, commit, session, output, context, java_file, original)
    print(output)
    return int(failed)


def measure(options, commit, session, output, context, java_file, original):
    failed = False
    with output.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        for repetition in range(1, options.repeticiones + 1):
            for variant, dockerfile in VARIANTS.items():
                tag = f"clab-reservas-b1:{session}-{variant}-{repetition}"
                row = {
                    "fecha_hora": datetime.now().astimezone().isoformat(timespec="seconds"),
                    "commit_base": commit,
                    "variante": variant,
                    "repeticion": repetition,
                    "estado": "error_build",
                }
                try:
                    start = time.perf_counter()
                    run("docker", "build", "--no-cache", "--platform", options.plataforma,
                        "-f", str(dockerfile), "-t", tag, ".", cwd=context)
                    row["build_sin_cache_segundos"] = f"{time.perf_counter() - start:.3f}"
                    row["estado"] = "error_inspect"
                    row["imagen_base_bytes"] = int(
                        run("docker", "image", "inspect", "--format", "{{.Size}}",
                            tag, capture=True)
                    )
                    row["estado"] = "error_rebuild"
                    # El identificador evita reutilizar el resultado de otra reconstrucción.
                    marker = f"// B1: {session}-{variant}-{repetition}\n".encode("ascii")
                    try:
                        java_file.write_bytes(marker + original)
                        start = time.perf_counter()
                        run("docker", "build", "--platform", options.plataforma,
                            "-f", str(dockerfile), "-t", f"{tag}-cache", ".", cwd=context)
                        row["rebuild_con_cache_segundos"] = f"{time.perf_counter() - start:.3f}"
                    finally:
                        java_file.write_bytes(original)
                    if options.red:
                        row["estado"] = "error_arranque"
                        seconds = measure_startup(options, tag)
                        row["arranque_saludable_segundos"] = f"{seconds:.3f}"
                    row["estado"] = "ok"
                except (subprocess.CalledProcessError, RuntimeError, ValueError) as error:
                    failed = True
                    print(f"{tag}: {error}", flush=True)
                writer.writerow(row)
                stream.flush()
    return failed


def measure_startup(options, image):
    health_format = "{{if .State.Health}}{{.State.Health.Status}}{{end}}"
    postgres_health = run(
        "docker", "inspect", "--format", health_format, options.postgres, capture=True
    )
    if postgres_health != "healthy":
        raise RuntimeError("PostgreSQL debe estar healthy antes de iniciar la medición.")

    container = run(
        "docker", "create", "--network", options.red,
        "--env-file", str(options.archivo_env.resolve()),
        "--env", "SPRING_PROFILES_ACTIVE=e2", image, capture=True,
    )
    try:
        start = time.perf_counter()
        deadline = start + options.espera_salud
        run("docker", "start", container, capture=True)
        while time.perf_counter() < deadline:
            status = run(
                "docker", "inspect", "--format",
                "{{.State.Status}} " + health_format, container, capture=True,
            )
            state, _, health = status.partition(" ")
            if time.perf_counter() >= deadline:
                break
            if state != "running" or health in {"", "unhealthy"}:
                raise RuntimeError(f"Reservas no llegó a healthy ({status.strip()}).")
            if health == "healthy":
                return time.perf_counter() - start
            time.sleep(0.25)
        raise RuntimeError(f"Reservas superó el plazo de {options.espera_salud} s.")
    finally:
        run("docker", "rm", "-f", container, capture=True)


if __name__ == "__main__":
    raise SystemExit(main())

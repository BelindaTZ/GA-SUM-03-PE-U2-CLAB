"""Mide el tamaño y el tiempo de construcción sin caché de las imágenes B1."""

import argparse
import csv
import shutil
import subprocess
import time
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


def run(*args, capture=False):
    result = subprocess.run(
        args, cwd=ROOT, check=True, text=True, stdout=subprocess.PIPE if capture else None
    )
    return result.stdout.strip() if capture else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plataforma", required=True, help="Por ejemplo, linux/amd64")
    parser.add_argument("--repeticiones", type=int, default=3)
    options = parser.parse_args()
    if options.repeticiones < 3:
        parser.error("B1 requiere al menos tres repeticiones por variante.")
    for path in ("pom.xml", "mvnw", SERVICE / "pom.xml", *VARIANTS.values()):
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
                        "-f", str(dockerfile), "-t", tag, ".")
                    row["build_sin_cache_segundos"] = f"{time.perf_counter() - start:.3f}"
                    row["estado"] = "error_inspect"
                    row["imagen_base_bytes"] = int(
                        run("docker", "image", "inspect", "--format", "{{.Size}}",
                            tag, capture=True)
                    )
                    row["estado"] = "ok"
                except (subprocess.CalledProcessError, ValueError) as error:
                    failed = True
                    print(f"{tag}: {error}", flush=True)
                writer.writerow(row)
                stream.flush()
    print(output)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())

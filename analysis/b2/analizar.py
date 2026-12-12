"""Genera tablas y gráficos del experimento B2 a partir de los CSV de data/b2."""

import argparse
import csv
import hashlib
import statistics
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


ROOT = Path(__file__).resolve().parents[2]
UMBRAL_UNHEALTHY = 20.0
UMBRAL_RECUPERACION_BD = 20.0
UMBRAL_REINICIO = 30.0
TIMEOUT_NGINX = 15.0  # proxy_read_timeout de infra/nginx/nginx.conf


def leer_csv(ruta):
    with ruta.open(newline="", encoding="utf-8") as archivo:
        return list(csv.DictReader(archivo))


def verificar_integridad(datos):
    for linea in (datos / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        esperado, nombre = linea.split(maxsplit=1)
        real = hashlib.sha256((datos / nombre).read_bytes()).hexdigest()
        if real != esperado:
            raise SystemExit(f"{nombre} no coincide con SHA256SUMS. No se analizan datos alterados.")


def num(valor, decimales=1):
    return f"{valor:.{decimales}f}".replace(".", "{,}")


def resumen(valores):
    return min(valores), statistics.median(valores), max(valores)


def tabla(ruta, columnas, encabezado, filas):
    lineas = [
        r"\begin{center}", r"\small", rf"\begin{{tabular}}{{{columnas}}}", r"\toprule",
        " & ".join(encabezado) + r" \\", r"\midrule",
        *(" & ".join(str(celda) for celda in fila) + r" \\" for fila in filas),
        r"\bottomrule", r"\end{tabular}", r"\end{center}",
    ]
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--datos", type=Path, default=ROOT / "data" / "b2")
    parser.add_argument("--salida", type=Path, default=Path(__file__).resolve().parent / "resultados")
    args = parser.parse_args()

    verificar_integridad(args.datos)
    caida = leer_csv(args.datos / "caida_bd.csv")
    respuestas = leer_csv(args.datos / "respuestas_caida_bd.csv")
    reinicio = leer_csv(args.datos / "reinicio_proceso.csv")
    if any(fila["estado"] != "completado" for fila in caida + reinicio):
        raise SystemExit("Hay repeticiones incompletas; revisar los CSV antes de analizar.")
    args.salida.mkdir(parents=True, exist_ok=True)

    a_unhealthy = [float(f["segundos_a_unhealthy"]) for f in caida]
    bd_a_healthy = [float(f["segundos_bd_a_healthy"]) for f in caida]
    a_healthy = [float(f["segundos_a_healthy"]) for f in reinicio]
    codigos = Counter(f["codigo_http"] for f in respuestas)
    ms_por_rep = {}
    for fila in respuestas:
        ms_por_rep.setdefault(fila["repeticion"], []).append(float(fila["milisegundos"]))

    tabla(args.salida / "tabla_caida.tex", "rrrrrrcc",
          ("Rep.", "A unhealthy (s)", "Solic.", "503", "2xx", "Otras", "Recuperación (s)", "Datos"),
          [(f["repeticion"], num(float(f["segundos_a_unhealthy"])), f["solicitudes_realizadas"],
            f["respuestas_503"], f["respuestas_2xx"], f["respuestas_otras"],
            num(float(f["segundos_bd_a_healthy"])), "sí" if f["datos_conservados"] == "si" else "no")
           for f in caida])

    tabla(args.salida / "tabla_reinicio.tex", "rcrrr",
          ("Rep.", "Código de salida", "A healthy (s)", "Reinicios antes", "Reinicios después"),
          [(f["repeticion"], f["codigo_salida_contenedor"], num(float(f["segundos_a_healthy"])),
            f["reinicios_antes"], f["reinicios_despues"]) for f in reinicio])

    total = len(respuestas)
    lat_min, lat_med, lat_max = resumen([float(f["milisegundos"]) for f in respuestas])
    detalle_codigos = ", ".join(f"{cantidad} con HTTP {codigo}" for codigo, cantidad in sorted(codigos.items()))
    hipotesis = [
        ("Respuesta 503 con \\texttt{DEPENDENCIA\\_NO\\_DISPONIBLE} durante la caída",
         f"{detalle_codigos} de {total}; latencia mediana {num(lat_med / 1000)}\\,s",
         "sí" if codigos.get("503", 0) == total else "no"),
        (f"\\texttt{{unhealthy}} en $\\leq {int(UMBRAL_UNHEALTHY)}$\\,s",
         "{} a {}\\,s (mediana {}\\,s)".format(*(num(v) for v in (min(a_unhealthy), max(a_unhealthy),
                                                                 statistics.median(a_unhealthy)))),
         "sí" if max(a_unhealthy) <= UMBRAL_UNHEALTHY else "no"),
        (f"\\texttt{{healthy}} en $\\leq {int(UMBRAL_RECUPERACION_BD)}$\\,s tras restaurar la base, sin reinicio y con datos",
         "{} a {}\\,s; {} reinicios; datos conservados en {}/{}".format(
             num(min(bd_a_healthy)), num(max(bd_a_healthy)),
             sum(int(f["reinicios_reservas"]) for f in caida),
             sum(f["datos_conservados"] == "si" for f in caida), len(caida)),
         "sí" if max(bd_a_healthy) <= UMBRAL_RECUPERACION_BD
         and all(f["reinicios_reservas"] == "0" and f["datos_conservados"] == "si" for f in caida) else "no"),
        (f"\\texttt{{healthy}} en $\\leq {int(UMBRAL_REINICIO)}$\\,s tras \\texttt{{kill -KILL}}",
         "{} a {}\\,s (mediana {}\\,s); código de salida {}".format(
             num(min(a_healthy)), num(max(a_healthy)), num(statistics.median(a_healthy)),
             ", ".join(sorted({f["codigo_salida_contenedor"] for f in reinicio}))),
         "sí" if max(a_healthy) <= UMBRAL_REINICIO else "no"),
    ]
    tabla(args.salida / "hipotesis.tex", "p{0.36\\linewidth}p{0.42\\linewidth}c",
          ("Hipótesis", "Resultado medido", "¿Se cumple?"), hipotesis)

    plt.rcParams.update({"font.size": 10, "savefig.dpi": 180})
    fig, ejes = plt.subplots(1, 3, figsize=(10, 3.4))
    for eje, valores, umbral, titulo in (
        (ejes[0], a_unhealthy, UMBRAL_UNHEALTHY, "Caída BD → unhealthy"),
        (ejes[1], bd_a_healthy, UMBRAL_RECUPERACION_BD, "BD saludable → healthy"),
        (ejes[2], a_healthy, UMBRAL_REINICIO, "kill -KILL → healthy"),
    ):
        eje.bar([0], [statistics.median(valores)], width=0.5, color="#9ab8d6", label="Mediana")
        eje.scatter([0] * len(valores), valores, color="#1f4e79", zorder=3, label="Repeticiones")
        eje.axhline(umbral, color="#c0392b", linestyle="--", label="Umbral de la hipótesis")
        eje.set_title(titulo)
        eje.set_xticks([])
        eje.set_ylabel("segundos")
        eje.set_ylim(0, max(max(valores), umbral) * 1.2)
    ejes[0].legend(loc="lower left", fontsize=8)
    fig.tight_layout()
    for extension in ("pdf", "png"):
        fig.savefig(args.salida / f"tiempos.{extension}", bbox_inches="tight")
    plt.close(fig)

    fig, eje = plt.subplots(figsize=(7, 3.4))
    for repeticion, valores in sorted(ms_por_rep.items()):
        eje.plot(range(1, len(valores) + 1), [v / 1000 for v in valores], marker="o", markersize=3,
                 label=f"Repetición {repeticion}")
    eje.axhline(TIMEOUT_NGINX, color="#c0392b", linestyle="--", label="proxy_read_timeout de Nginx")
    eje.set_xlabel("Solicitud durante la caída (una por segundo)")
    eje.set_ylabel("Tiempo de respuesta (s)")
    eje.set_ylim(0, max(lat_max / 1000, 1) * 1.25)
    eje.legend(fontsize=8, ncol=3)
    fig.tight_layout()
    for extension in ("pdf", "png"):
        fig.savefig(args.salida / f"latencias_caida.{extension}", bbox_inches="tight")
    plt.close(fig)

    lineas = [
        f"{hashlib.sha256(ruta.read_bytes()).hexdigest()}  {ruta.name}"
        for ruta in sorted(args.salida.iterdir()) if ruta.name != "SHA256SUMS"
    ]
    (args.salida / "SHA256SUMS").write_text("\n".join(lineas) + "\n", encoding="ascii", newline="\n")
    print(f"Resultados en {args.salida}")


if __name__ == "__main__":
    main()
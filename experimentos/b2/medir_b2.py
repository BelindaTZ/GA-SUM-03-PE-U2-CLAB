"""Mide la recuperación ante fallos del experimento B2.

Escenario 1: caída de la base de datos de Reservas.
Escenario 2: terminación forzada del proceso Java de Reservas.

Requiere el sistema levantado con docker-compose.yml y docker-compose.scale.yml,
una sola réplica de Reservas y un JWT vigente en la variable B2_TOKEN.
"""

import argparse
import csv
import hashlib
import json
import os
import subprocess
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
# Sin proxy del sistema: las solicitudes van directo a 127.0.0.1.
HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
COMPOSE = ("docker", "compose", "-f", "docker-compose.yml", "-f", "docker-compose.scale.yml")
CAMPOS_CAIDA = (
    "fecha_hora", "commit_base", "repeticion", "hora_detencion_bd", "hora_unhealthy",
    "segundos_a_unhealthy", "solicitudes_realizadas", "respuestas_503", "respuestas_2xx",
    "respuestas_otras", "hora_bd_saludable", "hora_healthy", "segundos_bd_a_healthy",
    "reinicios_reservas", "datos_conservados", "estado",
)
CAMPOS_RESPUESTAS = ("fecha_hora", "repeticion", "endpoint", "codigo_http", "codigo_error", "milisegundos")
CAMPOS_REINICIO = (
    "fecha_hora", "commit_base", "repeticion", "motivo_terminacion", "hora_terminacion",
    "hora_fin_contenedor", "codigo_salida_contenedor", "hora_inicio_contenedor", "hora_healthy",
    "segundos_a_healthy", "reinicios_antes", "reinicios_despues", "estado",
)


def ahora():
    return datetime.now().astimezone()


def iso(momento):
    return momento.isoformat(timespec="milliseconds") if momento else ""


def ejecutar(*args, capturar=True):
    resultado = subprocess.run(
        args, cwd=ROOT, check=True, text=True,
        stdout=subprocess.PIPE if capturar else None, stderr=subprocess.PIPE,
    )
    return resultado.stdout.strip() if capturar else ""


def id_contenedor(servicio):
    salida = ejecutar(*COMPOSE, "ps", "-q", servicio)
    ids = salida.split()
    if len(ids) != 1:
        raise SystemExit(f"Se esperaba un contenedor de {servicio} y hay {len(ids)}.")
    return ids[0]


def estado(contenedor):
    datos = json.loads(ejecutar("docker", "inspect", contenedor))[0]
    return {
        "salud": (datos["State"].get("Health") or {}).get("Status", ""),
        "reinicios": datos["RestartCount"],
        "inicio": datos["State"]["StartedAt"],
        "fin": datos["State"]["FinishedAt"],
    }


def esperar_salud(contenedor, objetivo, limite_segundos, condicion=None):
    fin = time.monotonic() + limite_segundos
    while time.monotonic() < fin:
        actual = estado(contenedor)
        if actual["salud"] == objetivo and (condicion is None or condicion(actual)):
            return ahora()
        time.sleep(0.5)
    return None


def solicitar(metodo, url, token, cuerpo=None, limite=40):
    datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
    peticion = urllib.request.Request(url, data=datos, method=metodo)
    peticion.add_header("Authorization", f"Bearer {token}")
    if datos:
        peticion.add_header("Content-Type", "application/json")
    inicio = time.perf_counter()
    try:
        with HTTP.open(peticion, timeout=limite) as respuesta:
            codigo, texto = respuesta.status, respuesta.read().decode(errors="replace")
    except urllib.error.HTTPError as error:
        codigo, texto = error.code, error.read().decode(errors="replace")
    except (urllib.error.URLError, TimeoutError, ConnectionError) as error:
        codigo, texto = 0, str(error)
    milisegundos = round((time.perf_counter() - inicio) * 1000, 1)
    try:
        codigo_error = json.loads(texto).get("codigo", "") if codigo >= 400 else ""
    except (json.JSONDecodeError, AttributeError):
        codigo_error = ""
    return codigo, codigo_error, milisegundos, texto


def crear_reserva(base_url, token):
    for dias in range(7, 60):
        cuerpo = {
            "idLaboratorio": 3,
            "fechaReserva": (date.today() + timedelta(days=dias)).isoformat(),
            "horaInicio": "07:00",
            "horaFin": "08:00",
            "motivo": "Reserva de referencia para el experimento B2",
        }
        codigo, _, _, texto = solicitar("POST", f"{base_url}/reservas", token, cuerpo)
        if codigo == 201:
            return json.loads(texto)["idReserva"]
        if codigo != 409:
            raise SystemExit(f"No se pudo crear la reserva de referencia: HTTP {codigo} {texto}")
    raise SystemExit("No se encontró un horario libre para la reserva de referencia.")


def preparar_csv(ruta, campos):
    if ruta.exists():
        raise SystemExit(f"{ruta} ya existe. Los datos crudos no se sobrescriben.")
    with ruta.open("w", newline="", encoding="utf-8") as archivo:
        csv.writer(archivo).writerow(campos)


def agregar_fila(ruta, campos, fila):
    with ruta.open("a", newline="", encoding="utf-8") as archivo:
        csv.DictWriter(archivo, fieldnames=campos).writerow(fila)


def caida_bd(args, repeticion, commit, token, id_reserva, rutas):
    reservas = id_contenedor("reservas")
    db = id_contenedor("db-reservas")
    fila = {campo: "" for campo in CAMPOS_CAIDA}
    fila.update(fecha_hora=iso(ahora()), commit_base=commit, repeticion=repeticion)
    reinicios_antes = estado(reservas)["reinicios"]
    endpoint = f"/api/v1/reservas/{id_reserva}"
    respuestas = []
    bloqueo = threading.Lock()

    def consultar():
        momento = ahora()
        codigo, codigo_error, ms, _ = solicitar("GET", args.base_url.rstrip("/") + f"/reservas/{id_reserva}", token)
        with bloqueo:
            respuestas.append((momento, codigo, codigo_error, ms))

    try:
        ejecutar(*COMPOSE, "stop", "db-reservas")
        detencion = ahora()
        fila["hora_detencion_bd"] = iso(detencion)

        hora_unhealthy = None
        with ThreadPoolExecutor(max_workers=args.duracion_caida) as hilos:
            inicio = time.monotonic()
            for segundo in range(args.duracion_caida):
                hilos.submit(consultar)
                while time.monotonic() < inicio + segundo + 1:
                    if hora_unhealthy is None and estado(reservas)["salud"] == "unhealthy":
                        hora_unhealthy = ahora()
                    time.sleep(0.2)
        if hora_unhealthy is None:
            hora_unhealthy = esperar_salud(reservas, "unhealthy", 60)
        if hora_unhealthy:
            fila["hora_unhealthy"] = iso(hora_unhealthy)
            fila["segundos_a_unhealthy"] = round((hora_unhealthy - detencion).total_seconds(), 1)

        for momento, codigo, codigo_error, ms in sorted(respuestas):
            agregar_fila(rutas["respuestas"], CAMPOS_RESPUESTAS, {
                "fecha_hora": iso(momento), "repeticion": repeticion, "endpoint": endpoint,
                "codigo_http": codigo, "codigo_error": codigo_error, "milisegundos": ms,
            })
        codigos = [codigo for _, codigo, _, _ in respuestas]
        fila["solicitudes_realizadas"] = len(codigos)
        fila["respuestas_503"] = sum(c == 503 for c in codigos)
        fila["respuestas_2xx"] = sum(200 <= c < 300 for c in codigos)
        fila["respuestas_otras"] = len(codigos) - fila["respuestas_503"] - fila["respuestas_2xx"]
    finally:
        ejecutar(*COMPOSE, "start", "db-reservas")

    bd_saludable = esperar_salud(db, "healthy", 120)
    fila["hora_bd_saludable"] = iso(bd_saludable)
    recuperado = esperar_salud(reservas, "healthy", 180)
    fila["hora_healthy"] = iso(recuperado)
    if bd_saludable and recuperado:
        fila["segundos_bd_a_healthy"] = round((recuperado - bd_saludable).total_seconds(), 1)

    codigo, _, _, _ = solicitar("GET", args.base_url.rstrip("/") + f"/reservas/{id_reserva}", token)
    fila["datos_conservados"] = "si" if codigo == 200 else "no"
    fila["reinicios_reservas"] = estado(reservas)["reinicios"] - reinicios_antes
    fila["estado"] = "completado" if hora_unhealthy and recuperado else "incompleto"
    agregar_fila(rutas["caida"], CAMPOS_CAIDA, fila)
    return fila


def pid_java():
    salida = ejecutar(*COMPOSE, "exec", "-T", "reservas", "sh", "-c", "grep -l '^java$' /proc/[0-9]*/comm")
    pids = [linea.split("/")[2] for linea in salida.splitlines() if linea.startswith("/proc/")]
    if len(pids) != 1:
        raise SystemExit(f"Se esperaba un proceso Java y se encontraron {len(pids)}.")
    return pids[0]


def reinicio_proceso(args, repeticion, commit, rutas):
    reservas = id_contenedor("reservas")
    fila = {campo: "" for campo in CAMPOS_REINICIO}
    previo = estado(reservas)
    fila.update(fecha_hora=iso(ahora()), commit_base=commit, repeticion=repeticion,
                reinicios_antes=previo["reinicios"])
    pid = pid_java()
    fila["motivo_terminacion"] = f"kill -KILL {pid} dentro del contenedor (proceso java)"

    eventos = subprocess.Popen(
        ("docker", "events", "--filter", f"container={reservas}", "--filter", "event=die",
         "--format", "{{json .}}"),
        cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    )
    try:
        time.sleep(1)
        terminacion = ahora()
        ejecutar(*COMPOSE, "exec", "-T", "reservas", "kill", "-KILL", pid)
        fila["hora_terminacion"] = iso(terminacion)
        recuperado = esperar_salud(
            reservas, "healthy", 240, condicion=lambda actual: actual["inicio"] != previo["inicio"]
        )
    finally:
        eventos.terminate()
        salida_eventos, _ = eventos.communicate(timeout=10)

    despues = estado(reservas)
    for linea in salida_eventos.splitlines():
        try:
            fila["codigo_salida_contenedor"] = json.loads(linea)["Actor"]["Attributes"]["exitCode"]
        except (json.JSONDecodeError, KeyError):
            continue
    fila["hora_fin_contenedor"] = despues["fin"]
    fila["hora_inicio_contenedor"] = despues["inicio"]
    fila["hora_healthy"] = iso(recuperado)
    if recuperado:
        fila["segundos_a_healthy"] = round((recuperado - terminacion).total_seconds(), 1)
    fila["reinicios_despues"] = despues["reinicios"]
    fila["estado"] = "completado" if recuperado and fila["codigo_salida_contenedor"] else "incompleto"
    agregar_fila(rutas["reinicio"], CAMPOS_REINICIO, fila)
    return fila


def verificar_inicio():
    for servicio in ("db-reservas", "reservas"):
        if estado(id_contenedor(servicio))["salud"] != "healthy":
            raise SystemExit(f"{servicio} no está healthy. Levantar el sistema antes de medir.")


def generar_sha256(carpeta):
    lineas = [
        f"{hashlib.sha256(ruta.read_bytes()).hexdigest()}  {ruta.name}"
        for ruta in sorted(carpeta.glob("*.csv"))
    ]
    (carpeta / "SHA256SUMS").write_text("\n".join(lineas) + "\n", encoding="ascii", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--escenario", choices=("caida_bd", "reinicio_proceso", "ambos"), default="ambos")
    parser.add_argument("--repeticiones", type=int, default=5)
    parser.add_argument("--duracion-caida", type=int, default=30, help="segundos con la BD detenida")
    parser.add_argument("--pausa", type=int, default=30, help="segundos entre repeticiones")
    parser.add_argument("--base-url", default="http://127.0.0.1:8080/api/v1")
    parser.add_argument("--salida", type=Path, default=ROOT / "data" / "b2")
    args = parser.parse_args()

    token = os.environ.get("B2_TOKEN")
    if not token:
        raise SystemExit("Definir B2_TOKEN con un JWT vigente (scripts/generar-token.ps1).")
    args.salida.mkdir(parents=True, exist_ok=True)
    rutas = {
        "caida": args.salida / "caida_bd.csv",
        "respuestas": args.salida / "respuestas_caida_bd.csv",
        "reinicio": args.salida / "reinicio_proceso.csv",
    }
    commit = ejecutar("git", "rev-parse", "--short", "HEAD")
    verificar_inicio()

    if args.escenario in ("caida_bd", "ambos"):
        id_reserva = crear_reserva(args.base_url.rstrip("/"), token)
        preparar_csv(rutas["caida"], CAMPOS_CAIDA)
        preparar_csv(rutas["respuestas"], CAMPOS_RESPUESTAS)
        print(f"Reserva de referencia: {id_reserva}")
        for repeticion in range(1, args.repeticiones + 1):
            verificar_inicio()
            fila = caida_bd(args, repeticion, commit, token, id_reserva, rutas)
            print(f"Caída BD {repeticion}: {fila['estado']}, unhealthy en {fila['segundos_a_unhealthy']} s, "
                  f"503={fila['respuestas_503']} otras={fila['respuestas_otras']}")
            time.sleep(args.pausa)

    if args.escenario in ("reinicio_proceso", "ambos"):
        preparar_csv(rutas["reinicio"], CAMPOS_REINICIO)
        for repeticion in range(1, args.repeticiones + 1):
            verificar_inicio()
            fila = reinicio_proceso(args, repeticion, commit, rutas)
            print(f"Reinicio {repeticion}: {fila['estado']}, healthy en {fila['segundos_a_healthy']} s, "
                  f"salida={fila['codigo_salida_contenedor']}")
            time.sleep(args.pausa)

    generar_sha256(args.salida)
    print(f"Datos y SHA256SUMS en {args.salida}")


if __name__ == "__main__":
    main()
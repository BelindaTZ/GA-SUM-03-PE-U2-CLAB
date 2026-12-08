# GA-SUM-03 / PE-U2 — CLAB

Aplicaciones Distribuidas · Semana 7 (7–13 de diciembre de 2026) · Grupo EHPT. Cierre: 12 de diciembre, 23:59.

Microservicio principal: Reservas y Agenda. Repositorio independiente según la modalidad acordada previamente con el docente; no modifica el PFC original.

## Antecedentes
- [PFC actualizado (E2)](https://github.com/Danxxx777/clab-pfc-7a)
- [Diseño de microservicios](https://github.com/JulianaEmanuel/GA-TL-02-FORM-Taller)
- [Contrato OpenAPI y Postman](https://github.com/JulianaEmanuel/GA-TL-04-FORM-Taller)
- [Sistema legado](https://github.com/Danxxx777/Clab--Sistema)

## Organización
Consultar [REPARTO.md](REPARTO.md), [BITACORA.md](BITACORA.md) y las indicaciones locales de cada carpeta. Esta es una plantilla inicial, no una implementación ni una evidencia de ejecución. Los archivos técnicos pendientes se incorporan por sus responsables; no se incluyen configuraciones ficticias.

## Ejecución — Humberto Herrera Barco, con validación de Belinda Toaquiza Zambrano
Pendiente: documentar requisitos, versiones, preparación local de `.env` a partir de `.env.example`, generación de credenciales de prueba y JWT sin publicar secretos, arranque con `docker compose up --build --wait`, verificación de salud, acceso a Portainer y pruebas Postman. Añadir instrucciones de parada sin borrar volúmenes y comprobación desde clon limpio.

## Reproducibilidad — Juliana Emanuel Pino, Humberto Herrera Barco, Nixon Piguave Montaño
Cada responsable documentará comandos exactos, herramientas, condiciones, repeticiones y salida de su experimento en `experimentos/b1`, `b2` o `b3`. Nixon consolida los enlaces e instrucciones aquí. Verificar integridad de CSV con `data/SHA256SUMS`.

## Informe — Belinda Toaquiza Zambrano (estructura); Humberto Herrera Barco (compilación final)
Desde `docs/`, ejecutar:
```sh
pdflatex -interaction=nonstopmode -halt-on-error main.tex
biber main
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
```
Dependencias: distribución TeX, Biber, babel español, xcolor, geometry, graphicx, booktabs, tabularx, hyperref, csquotes, biblatex y estilo IEEE. El resultado es `docs/main.pdf`. El rojo identifica pendientes; eliminar los marcadores únicamente al completar su contenido.

## Video — todos; Nixon consolida el enlace
Pendiente: URL del video de 5–7 minutos, todos con rostro y voz, demostración completa y un experimento real.

## Entrega
Validar el repositorio público y preparar aparte el PDF identificativo de una página para SGA (fuera de esta estructura, sin responsable individual asignado).

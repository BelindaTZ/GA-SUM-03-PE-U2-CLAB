# Adaptado del Dockerfile de Reservas de Danxxx777/clab-pfc-7a (dbb9ac1).
# Construir con la raíz del repositorio como contexto. Spring Boot Actuator publica /health.
FROM eclipse-temurin:25.0.5.1_2-jdk-noble AS build

WORKDIR /build
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl unzip \
    && rm -rf /var/lib/apt/lists/*

COPY mvnw pom.xml ./
COPY .mvn/ .mvn/
COPY src/servicio-reservas/pom.xml src/servicio-reservas/pom.xml

RUN sed -i 's/\r$//' mvnw && sh ./mvnw -B -ntp -pl src/servicio-reservas -am dependency:go-offline

COPY src/servicio-reservas/src/ src/servicio-reservas/src/
RUN sh ./mvnw -B -ntp -pl src/servicio-reservas -am verify

FROM eclipse-temurin:25.0.5.1_2-jre-noble

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY --from=build /build/src/servicio-reservas/target/servicio-reservas-0.0.1-SNAPSHOT.jar app.jar
ENV SERVER_ADDRESS=0.0.0.0
EXPOSE 8082
USER 10001:10001
HEALTHCHECK --interval=10s --timeout=5s --start-period=30s --retries=3  \
    CMD curl -fsS --max-time 4 "http://127.0.0.1:${RESERVAS_PORT:-8082}/health" || exit 1
ENTRYPOINT ["java", "-jar", "app.jar"]

FROM maven:3.9-eclipse-temurin-17 AS build
WORKDIR /project/backend
COPY backend/pom.xml ./
RUN --mount=type=cache,id=selab5-maven,target=/root/.m2/repository,sharing=locked \
    for i in 1 2 3 4 5; do mvn -B -ntp test-compile && break; echo "maven retry $i"; sleep 20; done; mvn -B -ntp -o test-compile
COPY backend/src/main ./src/main
COPY frontend ../frontend
RUN --mount=type=cache,id=selab5-maven,target=/root/.m2/repository,sharing=locked \
    for i in 1 2 3 4 5; do mvn -B -ntp -DskipTests package && break; echo "maven retry $i"; sleep 20; done; mvn -B -ntp -o -DskipTests package

FROM eclipse-temurin:17-jre-jammy
WORKDIR /app
COPY --from=build /project/backend/target/selab-*.jar app.jar
ENV JAVA_TOOL_OPTIONS="-XX:MaxRAMPercentage=60 -XX:InitialRAMPercentage=15"
ARG APP_VERSION=local
ENV APP_VERSION=${APP_VERSION}
USER 10001:10001
EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=4s --start-period=180s --retries=4 \
    CMD wget -q -O - http://127.0.0.1:8080/actuator/health | grep -q '"status":"UP"' || exit 1
ENTRYPOINT ["java", "-jar", "app.jar"]

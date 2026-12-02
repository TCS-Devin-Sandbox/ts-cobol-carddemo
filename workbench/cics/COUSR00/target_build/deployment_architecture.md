# Deployment Architecture — CU00

- Local/dev: `docker compose up -d --wait postgres` (PostgreSQL 15, :5432); API `SPRING_PROFILES_ACTIVE=dev mvn spring-boot:run` (:8080, Flyway migrates); UI `npm run dev` (:5173).
- Workbench DB: PostgreSQL 15 on :5433 (`migrationdb`) for schema/migration verification.
- CI: `.github/workflows` run `mvn -B verify` (Testcontainers) and UI lint/typecheck/test/build.
- Containers: stateless API scales horizontally (keyset paging, no server session); Kubernetes optional (Deployment + Service, DB as managed PostgreSQL).

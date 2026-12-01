# Target Specification — CU00 / COUSR00C

Phase 3 output (skills `target-specification`, `target-specification-agent`). Inputs: `analysis.json`,
`transaction-groups.json`, `schema-map.json`. Target follows the repository stack (see required-specification.md).

## Source → target mapping

| Legacy (trace) | Target artefact | Spec |
|---|---|---|
| CU00 / COUSR00C MAIN-PARA | `GET /api/admin/users` (`UserAdminController.list`) | Stateless; JWT replaces COMMAREA; no JWT → 401 → UI sign-on (BR-CU00-01) |
| PROCESS-ENTER-KEY browse | `?startId=<USRIDIN>` | Rows with `user_id COLLATE "C" >= startId`, `ORDER BY ASC LIMIT 11` (10 + look-ahead) |
| PROCESS-PF8-KEY / PAGE-FORWARD | `?startId=&after=<lastKey>` | `> after`; `hasNext = rows > 10` (BR-CU00-07) |
| PROCESS-PF7-KEY / PAGE-BACKWARD | `?startId=&before=<firstKey>` | `< before ORDER BY DESC LIMIT 10`, reversed to ascending |
| Selection U/D (BR-CU00-04/05/06) | UI only | First non-blank row wins; U/u → `/admin/users/update`, D/d → `/admin/users/delete` (route state `userId`); other → `Invalid selection. Valid values are U and D` and still browse from Search User ID (page 1) |
| PF3 (BR-CU00-14) | UI `F3=Back` → `/admin` | |
| PF7 page ≤ 1 / PF8 no next (BR-CU00-08/09) | UI messages, no request | exact legacy texts |
| ENDFILE / NOTFND / other RESP (BR-CU00-10..13) | `UserPage.message` / `ApiException` | exact legacy texts; DB error → `Unable to lookup User...` |
| COUSR0A map | `UserListPage.tsx` (React 18 + MUI) | Search maxLength 8, Sel maxLength 1, columns User ID / First Name / Last Name / Type, key bar |
| COCOM01Y + CU00-INFO | `UserPage{rows,firstKey,lastKey,hasNext,message}` + React state | page number kept client-side |
| USRSEC KSDS | `user_security` table (Flyway V3 + V4) | identity PK `user_security_id`, UNIQUE `user_id`, `created_at`/`updated_at`; see `schema-map.json`, `database/` |
| CSD RESSEC(NO) | Spring Security `hasRole("ADMIN")` + `RequireAdmin` route | closes legacy gap |

## Build targets

| Target | Build | Run / port | Health |
|---|---|---|---|
| API `carddemo-online-api` | `mvn -B verify` (Java 21, Spring Boot 3.3, Flyway) | `SPRING_PROFILES_ACTIVE=dev mvn spring-boot:run` :8080 | `GET /actuator/health` |
| React `carddemo-online-ui` | `npm run lint && npm run typecheck && npm run build` (Vite) | `npm run dev` :5173 | — |
| Angular (skill reference) | not built in this repo; route `/admin/users`, `UserListComponent`, ReactiveForms, `canActivate:[AdminGuard]` | — | — |
| PostgreSQL | `postgres:15-alpine` (compose); RDS 16 reference in `database/aws_rds.tf` | :5432 | `pg_isready` |

## Environment variables

| Variable | Required | Purpose |
|---|---|---|
| DB_URL / DB_USER / DB_PASSWORD | yes (defaults for local only) | JDBC connection |
| JWT_SECRET | yes | Token signing (≥ 32 chars, Secrets Manager in prod) |
| ADMIN_PASSWORD / USER_PASSWORD | dev only | Seed sign-on users |
| SPRING_PROFILES_ACTIVE | no | `dev` enables local secrets file |

## CI/CD

Existing `.github/workflows` (`parity.yml`, `shadow.yml`) cover batch parity only; the online API/UI checks above are run locally (blueprint `lint`/`test`). Docker/ECR/ECS/Terraform stages
from the skill are out of scope for this repository (no deploy pipeline exists); `database/aws_rds.tf` is reference only.

## Non-functional targets

Single-page latency < 500 ms (one indexed query); TS strict; labelled inputs; no password field in any CU00 response.

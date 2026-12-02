# Build Specification & Results — CU00

| Build | Command | Result |
|---|---|---|
| API | `mvn -B verify` (Java 21 runtime, target 17, Testcontainers postgres:15-alpine) | exit 0, 370 tests, 0 failures; `UserAdminIntegrationTest` 16/16 |
| UI lint + typecheck | `npm run lint && npm run typecheck` | pass |
| UI tests | `npx vitest run` | 17 files, 142 tests passed (incl. updated CU00 invalid-selection test) |
| UI build | `npm run build` | built |

Code changes: CHG-01..03 in `implementation_blueprint.json` (UI only; API unchanged).

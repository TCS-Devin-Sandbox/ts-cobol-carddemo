# Workbench Run Report — CU00 / COUSR00C

| Phase | Agent | Status | Outputs |
|---|---|---|---|
| discovery | legacy-agent (legacy-md) | PASS | analysis.json, legacy.md |
| discovery | required-specification-md | PASS | required-specification.md |
| transform | transaction-grouper (transaction-grouping) | PASS | transaction-groups.json |
| transform | schema-provisioner (database-agent) | PASS | schema-map.json, schema/000_master_migration.sql, database/ |
| build | target-specification | PASS | target-specification.md |
| quality | validation-auditor (target-validation) | WARN | audit-report.json, audit-report.md |
| target-build | target-builder | PENDING | — |

Quality gate WARN: no failing checks after the V08 UI fix (`UserListPage.tsx`) and the D01/D02 Flyway migration (`V4__user_security_surrogate_key.sql`). The 4 warnings are documented deviations or need inputs from outside the repo. Phase 5 was not requested in this run. See [audit-report.md](audit-report.md).

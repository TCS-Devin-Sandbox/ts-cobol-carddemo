# Workbench Run Report — CU00 / COUSR00C

| Phase | Agent | Status | Outputs |
|---|---|---|---|
| discovery | legacy-agent (legacy-md) | PASS | analysis.json, legacy.md |
| discovery | required-specification-md | PASS | required-specification.md |
| transform | transaction-grouper (transaction-grouping) | PASS | transaction-groups.json |
| transform | schema-provisioner (database-agent) | PASS | schema-map.json, schema/000_master_migration.sql, database/ |
| build | target-specification | PASS | target-specification.md |
| quality | validation-auditor (target-validation) | FAIL | audit-report.json, audit-report.md |
| target-build | target-builder | PENDING | — |

Quality gate FAIL — V08 (invalid selection in the UI does not re-browse as COUSR00C does) and D01 (existing `user_security` table has a natural, not surrogate, primary key) — stops Phase 5, which was not requested in this run. See [audit-report.md](audit-report.md).

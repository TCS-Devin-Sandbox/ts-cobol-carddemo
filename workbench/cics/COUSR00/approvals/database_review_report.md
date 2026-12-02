# Database Review Gate — Checkpoint 3 (CU00)

Generated: 2026-12-02T12:33:27+05:30 · Stage: 02-database-provisioning · Inputs: approved discovery + requirements (DR-CU00-001…004, IR-CU00-001)

## Artifacts (database/)

logical_data_model.json, physical_data_model.json, database_schema.sql, migration_scripts.sql, rollback_scripts.sql, entity_catalog.json, ddl_generation_report.md, data_mapping_specification.json, database_provisioning_spec.md, migration_checkpoint_strategy.md, plus cu00_queries.sql and ddl_execution.log.

## Reviewer checklist

| Check | Result |
|---|---|
| Entity definitions | UserSecurity (master) from USRSEC / CSUSR01Y |
| Table structure | carddemo.user_security: user_id CHAR(8), first_name CHAR(20), last_name CHAR(20), password_hash VARCHAR(100), user_type CHAR(1) CHECK A/U, filler CHAR(23) |
| Primary key | user_id (COLLATE "C"), index-only scan verified for paging |
| Foreign keys / relationships | none (USRSEC is standalone; CU00 uses no DB2) |
| VSAM/DB2 → PostgreSQL mapping | 6 PIC X fields → CHAR(n); password → bcrypt; no COMP/COMP-3 |
| Migration scripts | executed on PostgreSQL 15.20: load 10 rows, rerun = 0 new rows (restartable via migration_status) |
| Rollback | executed after load and on a clean DB: OK |
| Completeness | columns identical to repo Flyway V3__user_security.sql; CU00 queries return expected pages |

## Decision

Reply with **APPROVED_DATABASE** or **REJECTED_DATABASE** (with reasons). Target Build will not start until approval.

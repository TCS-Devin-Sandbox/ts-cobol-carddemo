# Database Provisioning Specification — CU00

- **Engine:** PostgreSQL 15 (matches repo `postgres:15-alpine`); local workbench instance port 5433.
- **Entity:** UserSecurity → `carddemo.user_security` (master data, owner: useradmin service). No FKs, no DB2 for CU00.
- **Access paths (cu00_queries.sql):** `>= startId`, `> after`, `< before DESC` with LIMIT 11 (10 + look-ahead) on the PK index.
- **Security/governance:** `password_hash` is sensitive — bcrypt only, never selected by CU00, masked in logs/exports; seed data synthetic (DUSRSECJ). Audit of changes belongs to CU01–CU03.
- **Caching:** not recommended (admin data, low volume, must be fresh after CU02/CU03).
- **Repo alignment:** schema is column-identical to Flyway `V3__user_security.sql`; the service may keep using V3 (public schema) — the workbench schema adds only `COLLATE "C"` explicitly and `migration_status`.
- **Rollback:** `rollback_scripts.sql` drops the workbench schema (idempotent).

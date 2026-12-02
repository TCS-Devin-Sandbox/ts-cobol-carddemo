# DDL Generation Report — CU00

Target: PostgreSQL 15.20, database `migrationdb` (localhost:5433), schema `carddemo`. Full log: `ddl_execution.log`.

| Step | Result |
|---|---|
| Rollback on a clean DB / after load | OK, idempotent |
| `database_schema.sql` | OK — `user_security` (6 columns, PK `user_id` COLLATE "C"), `migration_status` |
| `migration_scripts.sql` (first run / rerun) | OK — 10 rows (5 A, 5 U), all bcrypt; rerun inserts 0 (restartable) |
| Column parity with `carddemo-online-api` V3__user_security.sql | identical names and types |
| ENTER (`>= ''` LIMIT 11) | ADMIN001…USER0005 (10 rows, no next page) |
| Search `USER0003` | USER0003, USER0004, USER0005 |
| PF8 after ADMIN005 / PF7 before USER0001 | USER0001…USER0005 / ADMIN001…ADMIN005 |
| Search beyond last key | 0 rows → "You are at the top of the page..." (ER-CU00-002) |
| Plan for PF8 query | Index Only Scan on `user_security_pkey` |

Type conversion: all USRSEC fields are PIC X (no COMP/COMP-3) → CHAR(n); SEC-USR-PWD X(08) → bcrypt VARCHAR(100).

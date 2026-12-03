# CU00 / COUSR00C - CICS to React modernization artifacts

Pipeline: `workbench-orchestration-for-cics` rule, `cics-to-react` plugin skills.
Source: [COUSR00C.cbl](../../../app/cbl/COUSR00C.cbl), map [COUSR00.bms](../../../app/bms/COUSR00.bms),
record [CSUSR01Y](../../../app/cpy/CSUSR01Y.cpy), file USRSEC ([DUSRSECJ](../../../app/jcl/DUSRSECJ.jcl)).
Target: React 18 -> Node.js / Express -> PostgreSQL 16.

| # | Phase (skill) | Folder | Gate |
|---|---|---|---|
| 1 | CICS discovery (`discovery-agent`) | [01-discovery](01-discovery) | Pass - 1 transaction, 1 program, 8 copybooks, 1 map (59 named fields), 1 KSDS, 0 DB2 |
| 2 | Application analysis (`application-analysis-plugin`) | [02-application-analysis](02-application-analysis) | Pass - 16 paragraphs, 11 CICS commands, 4 XCTL targets, 0 SQL |
| 3 | Business rule extraction | [03-business-rules](03-business-rules) | Pass - 17 rules with source reference + snippet, 5 legacy quirks |
| 4 | Transaction grouping (`transaction-grouping-plugin`) | [04-transaction-grouping](04-transaction-grouping) | Pass - domain UserSecurityAdministration (CU00-CU03), unique routes/endpoints |
| 5 | UI modernization (`ui-modernization-plugin`) | [05-ui-modernization](05-ui-modernization) | Pass - all 59 BMS fields and 4 PF keys mapped to React |
| 6 | PostgreSQL migration (`postgresql-migration-plugin`) | [06-postgresql-migration](06-postgresql-migration) | Pass - DDL, load and validation executed on PostgreSQL 16 |

## Findings

* COUSR00C never checks `CDEMO-USER-TYPE`; admin-only access relies on the CA00 menu. The API must enforce the ADMIN role.
* `SEC-USR-PWD` is clear text on the host; the target stores a bcrypt hash and never returns it (`v_user_list`).
* Browse order follows the VSAM EBCDIC key order. `carddemo.ebcdic_sort_key()` reproduces it (lowercase < uppercase < digits).
* No RACF/ESM definitions exist in the repository, so transaction security is not derivable from source.
* CU01-CU03 are grouped into the domain by shared USRSEC and menu navigation but were not analyzed in this run.
* The repository already has a Spring Boot + React port of CU00 ([docs/online/CU00.md](../../../docs/online/CU00.md)); these artifacts specify the Node.js/Express target from the workbench rule.

## Verify the database artifacts

```sh
cd 06-postgresql-migration
psql -v ON_ERROR_STOP=1 -f schema.sql
psql -v ON_ERROR_STOP=1 -v usrsec_file=<USRSEC unload as text> -f migration_scripts.sql
psql -f validation_queries.sql
```

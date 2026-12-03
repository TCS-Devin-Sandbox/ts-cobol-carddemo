# USRSEC -> carddemo.user_security migration plan

1. **Extract** - close the CICS file (`CLOSEFIL`: `CEMT SET FIL(USRSEC) CLO`), unload the KSDS with IDCAMS REPRO to an 80-byte FB sequential file (same layout as `AWS.M2.CARDDEMO.USRSEC.PS`). Do not run `OPENFIL`: USRSEC stays closed from the unload until cut-over so no CU01/CU02/CU03 change is lost.
2. **Transfer / convert** - binary transfer, then EBCDIC (CP037) -> UTF-8 per record. CSUSR01Y has only PIC X fields: no COMP/COMP-3 conversion required.
3. **Provision** - `psql -v ON_ERROR_STOP=1 -f schema.sql` (pgcrypto, table, EBCDIC sort-key function, constraints, indexes, view).
4. **Load** - `psql -v usrsec_file=<file> -f migration_scripts.sql`: fixed-offset parse, right-trim, bcrypt the uppercased password, `ON CONFLICT DO NOTHING`.
5. **Validate** - `validation_queries.sql` and the reconciliation template.
6. **Cut-over** - point the Node.js user-admin service (`GET /api/users`) at the table; the CICS file, still closed since the extract, is never reopened (rollback: reopen with `OPENFIL` and discard the target table).

Security deviation: clear-text `SEC-USR-PWD` is never stored; sign-on must compare with `crypt()`/bcrypt.
Collation: queries order by `carddemo.ebcdic_sort_key(user_id)` to keep host browse order (lowercase < uppercase < digits).

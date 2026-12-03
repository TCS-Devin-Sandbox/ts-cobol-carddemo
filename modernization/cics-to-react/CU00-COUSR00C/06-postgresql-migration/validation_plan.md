# Validation plan - user_security

| Check | Method | Pass criterion |
|---|---|---|
| Row count | source non-blank records vs `count(*)` | equal |
| Primary key | `duplicate_keys`, `null_or_blank_keys` | 0 |
| Domain | `blank_user_type` | 0 |
| Domain (report) | `other_user_type` | reviewed; COUSR01C accepts any nonblank type, only `A` gets admin |
| Password protection | `unhashed_passwords` | 0 |
| Field fidelity | per-record compare of rtrim(field) for ID, names, type | 100% equal |
| Browse order | ids ordered by `ebcdic_sort_key` vs KSDS unload order | identical sequence |
| CU00 paging | `browse_queries.sql` page 1/next/prev vs CU00 screens | same 10 IDs per page |

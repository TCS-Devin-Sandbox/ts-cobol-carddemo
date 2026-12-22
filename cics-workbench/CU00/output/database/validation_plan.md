# Validation plan — USRSEC
| Check | Source | Target | Result (this run, DUSRSECJ seed) |
|---|---|---|---|
| Record count | 10 | `count(*)` | 10 = 10 PASS |
| Checksum (MD5 of ID\|first\|last\|type, sorted) | aaac3f2975bfbed20240e98595f5223e | `validate.sql` | equal PASS |
| Passwords hashed | — | `password_hash !~ '^\$2[aby]\$'` = 0 | 0 PASS |
| Duplicate business keys | — | 0 | 0 PASS |
| Duplicate insert of existing key rejected | — | `uq_user_security_user_id` | rejected PASS |
| `updated_at` maintained on UPDATE | — | trigger | PASS |
| Referential integrity / orphans | n/a (no FKs) | — | n/a |

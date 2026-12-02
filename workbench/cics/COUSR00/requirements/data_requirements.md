# Data Requirements — CU00 List Users

Derived from approved discovery (`../discovery/`).

| ID | Title | Requirement | Rules | Quirks |
|---|---|---|---|---|
| DR-CU00-001 | UserSecurity entity | user_id CHAR(8) PK; first_name CHAR(20); last_name CHAR(20); password_hash (never exposed); user_type CHAR(1) in {A,U}; filler CHAR(23). |  |  |
| DR-CU00-002 | Read-only access | CU00 performs keyed range reads only (no create/update/delete). | BR-CU00-024, BR-CU00-025, BR-CU00-026 |  |
| DR-CU00-003 | Ordering | Order by user_id ascending using a deterministic byte collation; EBCDIC order is a documented deviation unless reproduced. |  | Q-CU00-05 |
| DR-CU00-004 | Data load | Seed data equivalent to DUSRSECJ (10 users) available for tests. |  |  |

Search: user_id >= startId; paging: user_id > after (forward) / user_id < before (backward, DESC then reversed).

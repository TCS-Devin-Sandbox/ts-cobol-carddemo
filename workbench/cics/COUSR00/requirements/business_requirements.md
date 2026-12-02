# Business Requirements — CU00 List Users

Derived from approved discovery (`../discovery/`).

Capability: Administration – User Security Management (DOM-SEC-ADMIN). Outcome: administrators find users and route them to maintenance.

| ID | Title | Requirement | Rules | Quirks |
|---|---|---|---|---|
| BRQ-CU00-001 | Admin-only user directory | Only signed-on administrators (user type A) may list application users. | BR-CU00-001 | Q-CU00-07 |
| BRQ-CU00-002 | Find a user quickly | An administrator can browse all users in key order and jump to a user id. | BR-CU00-009 |  |
| BRQ-CU00-003 | Hand off to maintenance | From the list an administrator can open a user for update or delete. | BR-CU00-005, BR-CU00-006, BR-CU00-007 |  |
| BRQ-CU00-004 | Credential confidentiality | Passwords are never returned or displayed by the list. | BR-CU00-023 |  |

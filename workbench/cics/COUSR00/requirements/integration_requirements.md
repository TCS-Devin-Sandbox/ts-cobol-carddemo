# Integration Requirements — CU00 List Users

Derived from approved discovery (`../discovery/`).

| ID | Title | Requirement | Rules | Quirks |
|---|---|---|---|---|
| IR-CU00-001 | List users API | GET /api/admin/users?startId=&after=&before= -> {rows[{userId,firstName,lastName,userType}], firstKey, lastKey, hasNext, message}; page size 10. | BR-CU00-009, BR-CU00-016, BR-CU00-018, BR-CU00-020, BR-CU00-022 |  |
| IR-CU00-002 | Navigation contract | Selected user id passed to CU02/CU03 routes (replaces CDEMO-CU00-USR-SELECTED); COMMAREA replaced by JWT claims and client paging state. | BR-CU00-006, BR-CU00-007 |  |
| IR-CU00-003 | Error contract | API errors return {code, message}; DB failure -> 500 with 'Unable to lookup User...'. | BR-CU00-027 |  |

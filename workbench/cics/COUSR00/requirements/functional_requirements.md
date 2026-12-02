# Functional Requirements — CU00 List Users

Derived from approved discovery (`../discovery/`).

| ID | Title | Requirement | Rules | Quirks |
|---|---|---|---|---|
| FR-CU00-001 | Session guard | Unauthenticated access redirects to sign-on (CC00 equivalent); non-admin access is rejected (HTTP 403 / route guard). | BR-CU00-001, BR-CU00-029 | Q-CU00-07 |
| FR-CU00-002 | Initial list | On entry show page 1: the first 10 users in ascending user id order, page number 1. | BR-CU00-002, BR-CU00-010, BR-CU00-017 |  |
| FR-CU00-003 | Search from user id | ENTER with a Search User ID lists from the first id >= the entered value (GTEQ); blank searches from the start; field is cleared after success; page resets to 1. | BR-CU00-009, BR-CU00-010, BR-CU00-011 | Q-CU00-04 |
| FR-CU00-004 | Page forward | PF8 / Next shows the 10 users after the current last id; page +1; next-page availability by look-ahead. | BR-CU00-015, BR-CU00-016, BR-CU00-018, BR-CU00-019 |  |
| FR-CU00-005 | Page backward | PF7 / Previous shows the 10 users before the current first id, displayed ascending; page -1 (minimum 1). | BR-CU00-013, BR-CU00-020, BR-CU00-021 |  |
| FR-CU00-006 | Top boundary | Previous on page <= 1 keeps the list and shows 'You are already at the top of the page...'. | BR-CU00-012 |  |
| FR-CU00-007 | Bottom boundary | Next when no next page keeps the list and shows 'You are already at the bottom of the page...'. | BR-CU00-014 |  |
| FR-CU00-008 | Row selection | Each row has a 1-char action input; first non-blank action in row order wins; U/u opens Update (CU02), D/d opens Delete (CU03) with the row's user id. | BR-CU00-005, BR-CU00-006, BR-CU00-007 |  |
| FR-CU00-009 | Invalid selection | Any other action code shows 'Invalid selection. Valid values are U and D' and refreshes the list. | BR-CU00-008 | Q-CU00-09 |
| FR-CU00-010 | Back | PF3 / Back returns to the Admin menu (CA00). | BR-CU00-003 |  |
| FR-CU00-011 | Invalid key | Unsupported function keys show 'Invalid key pressed. Please see below...'. | BR-CU00-004 |  |
| FR-CU00-012 | Return from maintenance | Back from CU02/CU03 returns to the user list. |  |  |

## Acceptance criteria

- FR-CU00-001: No token -> /login; user type U -> 403
- FR-CU00-002: 10 rows, page=1, ascending ids
- FR-CU00-003: search 'USER0003' starts at USER0003; search 'B' starts at first id >= 'B'

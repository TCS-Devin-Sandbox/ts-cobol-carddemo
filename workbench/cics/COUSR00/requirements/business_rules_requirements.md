# Business Rules Requirements — CU00 List Users

Derived from approved discovery (`../discovery/`).

| ID | Title | Requirement | Rules | Quirks |
|---|---|---|---|---|
| ER-CU00-001 | Message catalogue | Messages reproduced verbatim: Invalid key pressed. Please see below...; Invalid selection. Valid values are U and D; Unable to lookup User...; You are already at the bottom of the page...; You are already at the top of the page...; You are at the top of the page...; You have reached the bottom of the page...; You have reached the top of the page... | BR-CU00-004, BR-CU00-008, BR-CU00-012, BR-CU00-014, BR-CU00-024, BR-CU00-025, BR-CU00-026, BR-CU00-027 |  |
| ER-CU00-002 | Empty result | Search beyond the last id shows an empty list and 'You are at the top of the page...' (source behaviour of STARTBR NOTFND). | BR-CU00-024 | Q-CU00-01 |
| ER-CU00-003 | Unavailable store | When the user store is unavailable (CLOSEFIL equivalent) show 'Unable to lookup User...' and keep the page usable. | BR-CU00-027 |  |

## Rule coverage

| Rule | Name | Covered by |
|---|---|---|
| BR-CU00-001 | No COMMAREA means not signed on | BRQ-CU00-001, FR-CU00-001 |
| BR-CU00-002 | First entry vs re-entry | FR-CU00-002 |
| BR-CU00-003 | AID key dispatch | FR-CU00-010, SR-CU00-003 |
| BR-CU00-004 | Invalid AID key | FR-CU00-011, ER-CU00-001 |
| BR-CU00-005 | First selected row wins | BRQ-CU00-003, FR-CU00-008 |
| BR-CU00-006 | Update action | BRQ-CU00-003, FR-CU00-008, IR-CU00-002 |
| BR-CU00-007 | Delete action | BRQ-CU00-003, FR-CU00-008, IR-CU00-002 |
| BR-CU00-008 | Invalid selection code | FR-CU00-009, ER-CU00-001 |
| BR-CU00-009 | Search start key | BRQ-CU00-002, FR-CU00-003, IR-CU00-001 |
| BR-CU00-010 | ENTER restarts page counter | FR-CU00-002, FR-CU00-003 |
| BR-CU00-011 | Clear search on success | FR-CU00-003 |
| BR-CU00-012 | PF7 top-of-list guard | FR-CU00-006, ER-CU00-001 |
| BR-CU00-013 | PF7 start key | FR-CU00-005 |
| BR-CU00-014 | PF8 bottom-of-list guard | FR-CU00-007, ER-CU00-001 |
| BR-CU00-015 | PF8 start key | FR-CU00-004 |
| BR-CU00-016 | Forward skip of current last key | FR-CU00-004, IR-CU00-001 |
| BR-CU00-017 | Page size | FR-CU00-002 |
| BR-CU00-018 | Forward look-ahead for next page | FR-CU00-004, IR-CU00-001 |
| BR-CU00-019 | Forward partial page | FR-CU00-004 |
| BR-CU00-020 | Backward skip and reverse fill | FR-CU00-005, IR-CU00-001 |
| BR-CU00-021 | Backward page number | FR-CU00-005 |
| BR-CU00-022 | Page boundary keys | IR-CU00-001 |
| BR-CU00-023 | Columns shown | BRQ-CU00-004 |
| BR-CU00-024 | Browse boundary - start not found | DR-CU00-002, ER-CU00-001, ER-CU00-002 |
| BR-CU00-025 | Browse boundary - end of file | DR-CU00-002, ER-CU00-001 |
| BR-CU00-026 | Browse boundary - start of file | DR-CU00-002, ER-CU00-001 |
| BR-CU00-027 | File error | IR-CU00-003, NFR-CU00-003, ER-CU00-001, ER-CU00-003 |
| BR-CU00-028 | Header | SR-CU00-001 |
| BR-CU00-029 | Default back target | FR-CU00-001 |

## Legacy quirk decisions

| Quirk | Decision |
|---|---|
| Q-CU00-01 | Reproduce message text for NOTFND; PF8 with blank last key cannot occur in target (Next disabled until a page is loaded). |
| Q-CU00-02 | Not reproduced (single response per request). |
| Q-CU00-03 | Not reproduced; keys derived from rows actually returned. |
| Q-CU00-04 | Reproduced (>= search). |
| Q-CU00-05 | Deviation: PostgreSQL C collation (ASCII); documented in docs/online/CU00.md. |
| Q-CU00-06 | Not applicable (HTTP request validation). |
| Q-CU00-07 | Fixed: admin role enforced server-side. |
| Q-CU00-08 | Dropped (dead storage). |
| Q-CU00-09 | Reproduced: invalid-selection message shown with refreshed list. |

# Screen Requirements (BMS COUSR0A -> React) — CU00 List Users

Derived from approved discovery (`../discovery/`).

| ID | Title | Requirement | Rules | Quirks |
|---|---|---|---|---|
| SR-CU00-001 | Page layout | Header (Tran CU00, Prog COUSR00C, titles, date mm/dd/yy, time hh:mm:ss), title 'List Users', Page indicator, search box, 10-row table (Sel, User ID, First Name, Last Name, Type), instruction line, message bar, function-key bar. | BR-CU00-028 |  |
| SR-CU00-002 | Field definitions | Search User ID max 8; Sel max 1 per row; User ID 8, First/Last Name 20, Type 1 (read-only). |  |  |
| SR-CU00-003 | Keyboard parity | Enter submits; F3/Escape back; F7/PageUp previous; F8/PageDown next; buttons for each. | BR-CU00-003 |  |
| SR-CU00-004 | Focus | Focus returns to Search User ID after every response (BMS cursor on USRIDIN). |  |  |
| SR-CU00-005 | Messages | Single message bar (error styling) shows the latest message from the catalogue. |  |  |

| BMS field | React element |
|---|---|
| USRIDIN | search text input (maxLength 8, autofocus) |
| SEL0001-SEL0010 | per-row action input (maxLength 1) |
| USRIDnn/FNAMEnn/LNAMEnn/UTYPEnn | table cells (read-only) |
| PAGENUM | page indicator |
| ERRMSG | message bar |
| TRNNAME/PGMNAME/TITLE01/02/CURDATE/CURTIME | shared header |

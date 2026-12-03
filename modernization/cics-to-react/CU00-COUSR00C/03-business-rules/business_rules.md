# CU00 / COUSR00C - Business Rules

| ID | Rule | Category | Source |
|---|---|---|---|
| CU00-BR-01 | A request without a COMMAREA (EIBCALEN = 0) is not served; control returns to sign-on (COSGN00C). | WORKFLOW | `app/cbl/COUSR00C.cbl:110` |
| CU00-BR-02 | On first entry (CDEMO-PGM-CONTEXT = 0) the program marks re-entry, clears the map and performs PROCESS-ENTER-KEY with a blank search, i.e. lists the first page of users from the lowest key. | WORKFLOW | `app/cbl/COUSR00C.cbl:115` |
| CU00-BR-03 | Each page shows at most 10 users (WS-IDX 1..10). | CALCULATION | `app/cbl/COUSR00C.cbl:300` |
| CU00-BR-04 | If Search User ID is blank the browse starts at LOW-VALUES (first record); otherwise it starts at the first user ID >= the entered value (STARTBR default GTEQ). | VALIDATION | `app/cbl/COUSR00C.cbl:218` |
| CU00-BR-05 | Only the first non-blank selection field in screen order (row 1..10) is processed; others are ignored. | VALIDATION | `app/cbl/COUSR00C.cbl:151` |
| CU00-BR-06 | Selection 'U' or 'u' transfers to User Update (COUSR02C) with the selected user ID in CDEMO-CU00-USR-SELECTED. | WORKFLOW | `app/cbl/COUSR00C.cbl:190` |
| CU00-BR-07 | Selection 'D' or 'd' transfers to User Delete (COUSR03C) with the selected user ID. | WORKFLOW | `app/cbl/COUSR00C.cbl:200` |
| CU00-BR-08 | Any other selection value shows 'Invalid selection. Valid values are U and D'; the list is still refreshed. | VALIDATION | `app/cbl/COUSR00C.cbl:212` |
| CU00-BR-09 | PF7 when page number <= 1 shows 'You are already at the top of the page...' without re-reading. | VALIDATION | `app/cbl/COUSR00C.cbl:251` |
| CU00-BR-10 | PF8 when NEXT-PAGE-FLG = 'N' shows 'You are already at the bottom of the page...'. | VALIDATION | `app/cbl/COUSR00C.cbl:273` |
| CU00-BR-11 | After filling 10 rows one extra READNEXT decides if a next page exists; page number increments only when rows were read. | CALCULATION | `app/cbl/COUSR00C.cbl:309` |
| CU00-BR-12 | READNEXT ENDFILE sets EOF and shows 'You have reached the bottom of the page...'. | VALIDATION | `app/cbl/COUSR00C.cbl:637` |
| CU00-BR-13 | READPREV ENDFILE shows 'You have reached the top of the page...'; STARTBR NOTFND shows 'You are at the top of the page...'. | VALIDATION | `app/cbl/COUSR00C.cbl:671` |
| CU00-BR-14 | Any other STARTBR/READNEXT/READPREV response sets the error flag and shows 'Unable to lookup User...'. | VALIDATION | `app/cbl/COUSR00C.cbl:610` |
| CU00-BR-15 | PF3 transfers back to the Admin Menu (COADM01C). | WORKFLOW | `app/cbl/COUSR00C.cbl:125` |
| CU00-BR-16 | Any key other than ENTER/PF3/PF7/PF8 shows CCDA-MSG-INVALID-KEY 'Invalid key pressed. Please see below...'. | VALIDATION | `app/cbl/COUSR00C.cbl:135` |
| CU00-BR-17 | Each row shows User ID, First Name, Last Name and User Type; the password is never displayed. | WORKFLOW | `app/cbl/COUSR00C.cbl:388` |

# Traceability Matrix — CU00 (seeded at Discovery; extended by later stages)

| Business rule | COBOL source | Screen element | Requirement | DB | Build | Validation |
|---|---|---|---|---|---|---|
| BR-CU00-001 No COMMAREA means not signed on | app/cbl/COUSR00C.cbl:110-112 | | BRQ-CU00-001, FR-CU00-001 | - | RequireAdmin + SecurityConfig | VALIDATED |
| BR-CU00-002 First entry vs re-entry | app/cbl/COUSR00C.cbl:115-119 | | FR-CU00-002 | - | UserListPage.tsx | VALIDATED |
| BR-CU00-003 AID key dispatch | app/cbl/COUSR00C.cbl:122-131 | | FR-CU00-010, SR-CU00-003 | - | UserListPage.tsx (useFunctionKeys) | VALIDATED |
| BR-CU00-004 Invalid AID key | app/cbl/COUSR00C.cbl:132-136 | | FR-CU00-011, ER-CU00-001 | - | useFunctionKeys onInvalid | VALIDATED |
| BR-CU00-005 First selected row wins | app/cbl/COUSR00C.cbl:151-183 | | BRQ-CU00-003, FR-CU00-008 | - | UserListPage.tsx enter() | VALIDATED |
| BR-CU00-006 Update action | app/cbl/COUSR00C.cbl:185-198 | | BRQ-CU00-003, FR-CU00-008, IR-CU00-002 | - | UserListPage.tsx enter() | VALIDATED |
| BR-CU00-007 Delete action | app/cbl/COUSR00C.cbl:200-208 | | BRQ-CU00-003, FR-CU00-008, IR-CU00-002 | - | UserListPage.tsx enter() | VALIDATED |
| BR-CU00-008 Invalid selection code | app/cbl/COUSR00C.cbl:209-214 | | FR-CU00-009, ER-CU00-001 | - | UserListPage.tsx enter() CHG-01 | VALIDATED |
| BR-CU00-009 Search start key | app/cbl/COUSR00C.cbl:218-222 | | BRQ-CU00-002, FR-CU00-003, IR-CU00-001 | carddemo.user_security / cu00_queries.sql | UserAdminService.list (>= startId) | VALIDATED |
| BR-CU00-010 ENTER restarts page counter | app/cbl/COUSR00C.cbl:227-228 | | FR-CU00-002, FR-CU00-003 | carddemo.user_security / cu00_queries.sql | UserListPage.tsx load(...,1) | VALIDATED |
| BR-CU00-011 Clear search on success | app/cbl/COUSR00C.cbl:229-231, 328 | | FR-CU00-003 | carddemo.user_security / cu00_queries.sql | UserListPage.tsx setStartInput('') | VALIDATED |
| BR-CU00-012 PF7 top-of-list guard | app/cbl/COUSR00C.cbl:248-255 | | FR-CU00-006, ER-CU00-001 | carddemo.user_security / cu00_queries.sql | UserListPage.tsx turn() | VALIDATED |
| BR-CU00-013 PF7 start key | app/cbl/COUSR00C.cbl:239-245 | | FR-CU00-005 | carddemo.user_security / cu00_queries.sql | UserListPage.tsx turn() before=firstKey | VALIDATED |
| BR-CU00-014 PF8 bottom-of-list guard | app/cbl/COUSR00C.cbl:268-277 | | FR-CU00-007, ER-CU00-001 | carddemo.user_security / cu00_queries.sql | UserListPage.tsx turn() | VALIDATED |
| BR-CU00-015 PF8 start key | app/cbl/COUSR00C.cbl:262-266 | | FR-CU00-004 | carddemo.user_security / cu00_queries.sql | UserListPage.tsx turn() after=lastKey | VALIDATED |
| BR-CU00-016 Forward skip of current last key | app/cbl/COUSR00C.cbl:288-290 | | FR-CU00-004, IR-CU00-001 | carddemo.user_security / cu00_queries.sql | UserAdminService.list (> after) | VALIDATED |
| BR-CU00-017 Page size | app/cbl/COUSR00C.cbl:292-306, 346-350 | | FR-CU00-002 | carddemo.user_security / cu00_queries.sql | UserAdminService.list PAGE_SIZE=10 | VALIDATED |
| BR-CU00-018 Forward look-ahead for next page | app/cbl/COUSR00C.cbl:308-316 | | FR-CU00-004, IR-CU00-001 | carddemo.user_security / cu00_queries.sql | UserAdminService.list LIMIT 11 hasNext | VALIDATED |
| BR-CU00-019 Forward partial page | app/cbl/COUSR00C.cbl:317-323 | | FR-CU00-004 | carddemo.user_security / cu00_queries.sql | UserAdminService.list message/hasNext | VALIDATED |
| BR-CU00-020 Backward skip and reverse fill | app/cbl/COUSR00C.cbl:342-360 | | FR-CU00-005, IR-CU00-001 | carddemo.user_security / cu00_queries.sql | UserAdminService.list DESC+reverse | VALIDATED |
| BR-CU00-021 Backward page number | app/cbl/COUSR00C.cbl:362-372 | | FR-CU00-005 | carddemo.user_security / cu00_queries.sql | UserListPage.tsx number-1 | VALIDATED |
| BR-CU00-022 Page boundary keys | app/cbl/COUSR00C.cbl:386-438 | | IR-CU00-001 | carddemo.user_security / cu00_queries.sql | UserAdminService.list firstKey/lastKey | VALIDATED |
| BR-CU00-023 Columns shown | app/cbl/COUSR00C.cbl:386-438 | | BRQ-CU00-004 | user_security (password_hash excluded) | User DTO (no password) | VALIDATED |
| BR-CU00-024 Browse boundary - start not found | app/cbl/COUSR00C.cbl:600-606 | | DR-CU00-002, ER-CU00-001, ER-CU00-002 | carddemo.user_security / cu00_queries.sql | UserAdminService.list top message | VALIDATED |
| BR-CU00-025 Browse boundary - end of file | app/cbl/COUSR00C.cbl:634-640 | | DR-CU00-002, ER-CU00-001 | carddemo.user_security / cu00_queries.sql | UserAdminService.list bottom message | VALIDATED |
| BR-CU00-026 Browse boundary - start of file | app/cbl/COUSR00C.cbl:668-674 | | DR-CU00-002, ER-CU00-001 | carddemo.user_security / cu00_queries.sql | UserAdminService.list (backward) | VALIDATED |
| BR-CU00-027 File error | app/cbl/COUSR00C.cbl:607-613, 641-647, 675-681 | | IR-CU00-003, NFR-CU00-003, ER-CU00-001, ER-CU00-003 | carddemo.user_security / cu00_queries.sql | ApiException/GlobalExceptionHandler | VALIDATED (partial: ER-CU00-003) |
| BR-CU00-028 Header | app/cbl/COUSR00C.cbl:562-581 | | SR-CU00-001 | - | ScreenHeader | VALIDATED |
| BR-CU00-029 Default back target | app/cbl/COUSR00C.cbl:506-517 | | FR-CU00-001 | - | RequireAdmin / navigate | VALIDATED |

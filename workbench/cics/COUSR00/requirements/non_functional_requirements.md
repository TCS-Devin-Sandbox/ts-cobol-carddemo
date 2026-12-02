# Non-Functional Requirements — CU00 List Users

Derived from approved discovery (`../discovery/`).

| ID | Title | Requirement | Rules | Quirks |
|---|---|---|---|---|
| NFR-CU00-001 | Security | JWT auth, admin role enforced server-side on API and route; passwords hashed and never serialised. |  | Q-CU00-07 |
| NFR-CU00-002 | Performance | List response p95 < 300 ms for 100k users (keyset paging, PK index, LIMIT 11). |  |  |
| NFR-CU00-003 | Logging/audit | Log file-access errors with cause (replaces DISPLAY RESP/REAS); no PII/password in logs. | BR-CU00-027 |  |
| NFR-CU00-004 | Statelessness | API is stateless; paging state carried by keys (scales horizontally). |  |  |
| NFR-CU00-005 | Accessibility | Keyboard-operable table and actions; labelled inputs. |  |  |

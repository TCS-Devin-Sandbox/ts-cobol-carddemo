# Spring Boot Application Design — CU00

| Component | File | Responsibility |
|---|---|---|
| `UserAdminController` | useradmin/UserAdminController.java | `GET /api/admin/users?startId&after&before` → `UserPage` |
| `UserAdminService.list` | useradmin/UserAdminService.java:46 | Keyset SQL; PAGE_SIZE=10; LIMIT 11 forward look-ahead; backward DESC then reverse; messages "You are at the top of the page..." / "You have reached the bottom of the page..." |
| DTOs | `User(userId, firstName, lastName, userType)`, `UserPage(rows, firstKey, lastKey, hasNext, message)` | password never in DTO (BRQ-CU00-004) |
| Errors | `ApiException` + `GlobalExceptionHandler` | DB failure → 500 `DB_ERROR` "Unable to lookup User..." (ER-CU00-003) |
| Security | trantype/security/SecurityConfig.java:44 | `/api/admin/users/**` `hasRole("ADMIN")` (fixes Q-CU00-07) |
| Data access | JdbcTemplate on `user_security` | read-only for CU00; transactions not required (single SELECT) |

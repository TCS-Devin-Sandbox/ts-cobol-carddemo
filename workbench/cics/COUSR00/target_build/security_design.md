# Security Design — CU00

- Authentication: JWT from `POST /api/auth/login` (CC00 port); session replaces COMMAREA.
- Authorization: server `/api/admin/users/**` → `hasRole("ADMIN")`; UI `RequireAdmin` guard redirects non-admins to sign-on before any fetch (test "MAIN-PARA rejects non-admin direct entry"). Closes legacy gap Q-CU00-07.
- Data protection: passwords stored as bcrypt; `User` DTO has no password; CU00 SQL never selects `password_hash`.
- Logging: DB failures logged by `GlobalExceptionHandler` without payloads; no PII in messages.

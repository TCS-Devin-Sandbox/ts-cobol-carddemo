# Target Architecture — CU00 List Users

```
React SPA (carddemo-online-ui, Vite + MUI, route /admin/users, RequireAdmin)
   │  HTTPS + JWT (Bearer)
   ▼
Spring Boot 3.3.5 API (carddemo-online-api, Java 17)
   SecurityConfig: /api/admin/users/** hasRole("ADMIN")
   UserAdminController GET /api/admin/users ─► UserAdminService.list (keyset paging, page 10 + look-ahead)
   │  JdbcTemplate
   ▼
PostgreSQL 15 — user_security (Flyway V3; workbench schema carddemo.user_security is column-identical)
```

| Layer | Legacy | Target |
|---|---|---|
| Presentation | BMS COUSR00/COUSR0A, 3270 | React `UserListPage` + shared `ScreenHeader`, `MessageLine`, `FunctionKeyBar`, `useFunctionKeys` |
| Control | COUSR00C MAIN-PARA / EIBAID | React handlers `enter()`, `turn()`, `back()`; Enter/F3/F7/F8 keyboard parity |
| Business | PROCESS-PAGE-FORWARD/BACKWARD | `UserAdminService.list(startId, after, before)` |
| Data | VSAM USRSEC STARTBR/READNEXT/READPREV | SQL `>=`, `>`, `< … DESC` with LIMIT |
| State | COMMAREA CDEMO-CU00-INFO | JWT claims + client state (`startId`, `firstKey`, `lastKey`, `hasNext`, page number) |
| Navigation | XCTL COADM01C / COUSR02C / COUSR03C | `navigate('/admin')`, `/admin/users/update|delete` with `state.selected` |

Boundary (MB-01): CU00 shares the `useradmin` module with CU01–CU03; CC00/CA00 (auth, menus) are reused.

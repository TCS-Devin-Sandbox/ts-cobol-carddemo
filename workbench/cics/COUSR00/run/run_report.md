# CU00 (COUSR00C) Run Report

Run: 2026-12-02 14:41:10 IST  ·  API http://localhost:8080  ·  UI http://127.0.0.1:5173

| Check | Result |
|---|---|
| Java 17 | PASS |
| Maven 3.9+ | PASS |
| Node.js 22.x / npm 10+ | PASS |
| Python venv packages | PASS |
| PostgreSQL 15 (:5433 migrationdb) | PASS |
| React build | PASS |
| Spring Boot build | PASS |
| Ports 8080/5173 free before launch | PASS |
| Spring Boot API running (:8080) | PASS |
| React UI running (:5173) | PASS |
| BDD 11 scenarios | PASS |
| API UserAdminIntegrationTest | PASS |
| React UserAdminPages tests | PASS |
| Database schema + data | PASS |

**Total: 14 passed, 0 failed.**

## CU00 job output (target)

```
Sign-on CC00 (admin) -> JWT acquired: eyJhbGciOiJIUzI1NiJ9.eyJ...
--- ENTER (initial, blank search)  ->  GET /api/admin/users?startId=
Page rows: 4  firstKey=ADMIN  lastKey=USER0001  hasNext=false  message=You have reached the bottom of the page...
  ADMIN      A
  ADMIN001      A
  USER      U
  USER0001      U
--- ENTER search 'USER'  ->  GET /api/admin/users?startId=USER
Page rows: 2  firstKey=USER  lastKey=USER0001  hasNext=false  message=You have reached the bottom of the page...
  USER      U
  USER0001      U
--- PF8 forward after ADMIN001  ->  GET /api/admin/users?startId=&after=ADMIN001
Page rows: 2  firstKey=USER  lastKey=USER0001  hasNext=false  message=You have reached the bottom of the page...
  USER      U
  USER0001      U
--- PF7 backward before USER  ->  GET /api/admin/users?startId=&before=USER
Page rows: 2  firstKey=ADMIN  lastKey=ADMIN001  hasNext=true  message=null
  ADMIN      A
  ADMIN001      A
--- Search beyond last key  ->  GET /api/admin/users?startId=ZZZZZZZZ
Page rows: 0  firstKey=null  lastKey=null  hasNext=false  message=You are at the top of the page...
--- Non-admin access (Q-CU00-07): HTTP 403
--- No token: HTTP 401
```

## Validation details

```
[INFO] Tests run: 16, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 11.23 s -- in com.carddemo.useradmin.UserAdminIntegrationTest
[INFO] Tests run: 16, Failures: 0, Errors: 0, Skipped: 0
[INFO] BUILD SUCCESS
 Test Files  1 passed (1)
      Tests  9 passed (9)
Database: rows=10 admins=5 bcrypt=true
```

Artifacts: console.log, cu00_job_output.json, bdd_results.xml, api_tests.txt, ui_tests.txt, api.log, ui.log

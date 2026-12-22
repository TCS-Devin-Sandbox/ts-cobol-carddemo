# Required Specification — CU00 / COUSR00C (List Users)

Phase 1b output (skill `required-specification-md`). Traceability: every requirement cites the source line in
`app/cbl/COUSR00C.cbl` (CBL), `app/bms/COUSR00.bms` (BMS), `app/csd/CARDDEMO.CSD` (CSD) or [`legacy.md`](legacy.md) rule ID.
Discovery timestamp: see `analysis.json.generated_at`.

## Functional requirements

| ID | Requirement for CU00 | Acceptance criterion | Source |
|---|---|---|---|
| FR-01 Screen fidelity | Show title, tran `CU00`, program `COUSR00C`, date `mm/dd/yy`, time `hh:mm:ss`, page number, Search User ID (max 8), 10 rows of Sel (max 1) / User ID (8) / First Name (20) / Last Name (20) / Type (1), message line, PF-key bar | Field lengths equal BMS LENGTH; labels equal BMS INITIAL text | BMS 29-463 |
| FR-02 Transaction completeness | CU00 → one UI route and one REST endpoint | React `/admin/users`; `GET /api/admin/users`; Angular route `/admin/users` (spec only) | CSD 449 |
| FR-03 Data integrity | USRSEC record → `user_security` row; X(n) → CHAR/VARCHAR(n); no record loss; password never returned | Row count = 10 seed records; checksum match on ID/name/type | CSUSR01Y, DUSRSECJ |
| FR-04 AuthN/AuthZ | Only admin users (type `A`) may list users | `GET /api/admin/users` without ADMIN role → 403; UI route guarded | legacy.md Security |
| FR-05 Error handling | File RESP other than NORMAL/NOTFND/ENDFILE → `Unable to lookup User...` | API returns structured error with that message (HTTP 5xx) | CBL 607-613 |
| FR-06 Dependencies | XCTL to COSGN00C, COADM01C, COUSR02C, COUSR03C | UI navigation: no session → sign-on; F3 → `/admin`; U → `/admin/users/update`; D → `/admin/users/delete` | CBL 110-211 |
| FR-07 Business rules | Implement BR-CU00-01..16 | One test per rule (see target-validation) | legacy.md |
| FR-08 Navigation | `CA00 option 1 → CU00`; `CU00 → PF3 → CA00`; `CU00 → U → CU02`; `CU00 → D → CU03` | Route map below | COADM02Y 26-29 |
| FR-09 Copybooks | COCOM01Y → session/route state; COUSR00 → `UserPage` DTO; CSUSR01Y → `User` DTO | DTO fields listed in transaction-groups.json | CBL 66-84 |
| FR-10 Data structures | USRSEC KSDS key `SEC-USR-ID` (8) → PK / unique business key; no alternate index; no FK | database/schema.sql | DUSRSECJ STEP02 |
| FR-11 Technology inventory | 1 transaction, 1 program, 8 copybooks, 1 BMS map, 1 VSAM file, 0 DB2 tables, 0 MQ queues, 1 JCL | `analysis.json.inventory_counts` | analysis.json |
| FR-12 API candidates | CU00 browse = `GET /api/admin/users?startId=&after=&before=` (page size 10) | Response `{rows, firstKey, lastKey, hasNext, message}` | CBL 282-379 |
| FR-13 Security discovery | No RACF profiles in repo; CSD `RESSEC(NO) CMDSEC(NO)` | User type A → role ADMIN; U → USER | CSD 456 |
| FR-14 Risks | COMMAREA browse state (High), collation (Medium), missing in-program auth (Medium), plain-text passwords (Medium) | Each risk has a mitigation in target-specification.md | legacy.md Risks |

### Screen navigation (FR-08)

```
CC00 COSGN00C (sign-on, type A)
 └── CA00 COADM01C (admin menu)
      └── option 1 → CU00 COUSR00C (List Users)
           ├── ENTER + Sel U → CU02 COUSR02C (Update User)
           ├── ENTER + Sel D → CU03 COUSR03C (Delete User)
           ├── PF7 / PF8     → CU00 (previous / next page)
           └── PF3           → CA00
```

### Program dependency deliverable (FR-06)

| Program | Dependency | Type |
|---|---|---|
| COUSR00C | COSGN00C | XCTL |
| COUSR00C | COADM01C | XCTL |
| COUSR00C | COUSR02C | XCTL |
| COUSR00C | COUSR03C | XCTL |
| COADM01C | COUSR00C | XCTL |
| COUSR00C | USRSEC | FILE browse |
| COUSR00C | COCOM01Y, COUSR00, COTTL01Y, CSDAT01Y, CSMSG01Y, CSUSR01Y | COPY |

### Business rule extraction example (FR-07)

```json
{"ruleId": "BR-CU00-05", "condition": "CDEMO-CU00-USR-SEL-FLG IN ('U','u')",
 "action": "XCTL COUSR02C with CDEMO-CU00-USR-SELECTED", "source": "app/cbl/COUSR00C.cbl:186-200"}
```

## Non-functional requirements

| ID | Requirement | CU00 target |
|---|---|---|
| NFR-01 Performance | Single page < 500 ms | One indexed range query `LIMIT 11` on PK |
| NFR-02 Security | JWT on every endpoint, parameterized SQL, no secrets in code, HTTPS in prod | Spring Security `hasRole("ADMIN")`; `JdbcTemplate` `?` binds |
| NFR-03 Availability | 99.9 % | Stateless API; DB HA per database/aws_rds.tf |
| NFR-04 Maintainability | TS strict, ESLint, unit tests | `npm run lint && npm run typecheck`, Vitest, JUnit + Testcontainers |
| NFR-05 Accessibility | Labels on all inputs, keyboard F3/F7/F8/Enter | `aria-label` per selection input, labeled search field |
| NFR-06 Traceability | Tran ID, program, file, copybook on every artefact | This folder; test names carry paragraph names |
| NFR-07 Auditability | Artefact, location, timestamp | `analysis.json.generated_at`, workbench-state.json |
| NFR-08 Accuracy | Program/transaction discovery ≥ 95 % | 1/1 transaction, 1/1 program, 16/16 paragraphs (deterministic parse) |
| NFR-09 Scalability | Large estates | `build_analysis.py` is per-transaction and parameterisable |

## Required deliverables → location

| Deliverable | File |
|---|---|
| Legacy inventory, transaction / program / copybook / BMS catalogs | `analysis.json`, `legacy.md` |
| Dependency matrix, screen navigation | this file, `transaction-groups.json` |
| Business rule catalog | `legacy.md` (BR-CU00-01..16) |
| COMMAREA catalog | `legacy.md` COMMAREA section |
| Data model inventory | `schema-map.json`, `database/` |
| Security inventory | `legacy.md` Security, `transaction-groups.json.security` |
| Migration risk assessment | `legacy.md` Risks |
| API candidate catalog | `transaction-groups.json.api_endpoints` |
| Modernization readiness report | `audit-report.md` |

## Technology stack

The skill's reference stack is Angular 17 / React 18 / Node 20 + Express / PostgreSQL 16. This repository already
standardised on **React 18 + Vite + MUI**, **Spring Boot 3.3 / Java 21**, **PostgreSQL 15**, JWT (see
`carddemo-online-api/pom.xml`, `docker-compose.yml`). The target specification follows the repository stack; the
Angular route and Node/Express items are specified but not built (recorded as a deviation in `audit-report.md`).

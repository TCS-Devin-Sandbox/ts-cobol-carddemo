# Stage 2 — Legacy Discovery Report (02-legacy-discovery-agent)

**Workload:** CICS transaction **CU00 — List Users** · program `app/cbl/COUSR00C.cbl` (695 lines) · mapset `app/bms/COUSR00.bms` (map `COUSR0A`, 463 lines) · symbolic map `app/cpy-bms/COUSR00.CPY`
**Generator:** `workbench/cics/COUSR00/tools/generate_discovery.py` (deterministic; BMS parsed by `tools/parse_bms.py`)

## 1. Application Inventory

| Item | Value |
|---|---|
| Application | CardDemo (CSD group `CARDDEMO`) |
| Transaction | CU00 → COUSR00C, profile DFHCICST, QUASIRENT |
| Screen | COUSR00 / COUSR0A, 24×80 |
| Data | USRSEC VSAM KSDS `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`, key 8 @0, LRECL 80 |
| Copybooks | COCOM01Y, COUSR00, COTTL01Y, CSDAT01Y, CSMSG01Y, CSUSR01Y, DFHAID, DFHBMSCA |
| DB2 / IMS / MQ / LINK / CALL | none |
| Pattern | Pseudo-conversational browse (inquiry), page size 10, state in COMMAREA |

## 2. Screen Inventory (`screen_inventory.json`)

89 DFHMDF fields: 59 named (11 unprotected inputs: `USRIDIN` + `SEL0001`–`SEL0010`; 48 protected outputs), literals and stoppers.

| Line | Content |
|---|---|
| 1–2 | Header: Tran `TRNNAME`, `TITLE01/02`, Date `CURDATE`, Prog `PGMNAME`, Time `CURTIME` |
| 4 | "List Users", Page `PAGENUM` |
| 6 | "Search User ID:" `USRIDIN` (8, green underline, cursor home) |
| 8–9 | Column headings: Sel / User ID / First Name / Last Name / Type |
| 10–19 | 10 rows: `SELnnnn`(1, input) `USRIDnn`(8) `FNAMEnn`(20) `LNAMEnn`(20) `UTYPEnn`(1) |
| 21 | "Type 'U' to Update or 'D' to Delete a User from the list" |
| 23 | `ERRMSG` (78, red bright) |
| 24 | ENTER=Continue F3=Back F7=Backward F8=Forward |

PF keys: ENTER (select/search), PF3 (back to CA00), PF7 (backward), PF8 (forward); any other key → "Invalid key pressed. Please see below...". Cursor is always placed on `USRIDIN` (`MOVE -1 TO USRIDINL`). Boundary messages are sent without ERASE.

## 3. Program Analysis & Call Hierarchy (`dependency_graph.json`)

```
MAIN-PARA
├─ EIBCALEN=0 → RETURN-TO-PREV-SCREEN (XCTL COSGN00C)
├─ first entry → PROCESS-ENTER-KEY → PROCESS-PAGE-FORWARD → SEND-USRLST-SCREEN
└─ re-entry → RECEIVE-USRLST-SCREEN, EVALUATE EIBAID
   ├─ ENTER → PROCESS-ENTER-KEY ─┬─ 'U' → XCTL COUSR02C
   │                             ├─ 'D' → XCTL COUSR03C
   │                             └─ PROCESS-PAGE-FORWARD
   ├─ PF3 → XCTL COADM01C
   ├─ PF7 → PROCESS-PF7-KEY → PROCESS-PAGE-BACKWARD
   └─ PF8 → PROCESS-PF8-KEY → PROCESS-PAGE-FORWARD
PROCESS-PAGE-FORWARD/BACKWARD → STARTBR, READNEXT/READPREV, INITIALIZE-/POPULATE-USER-DATA, ENDBR, SEND-USRLST-SCREEN → POPULATE-HEADER-INFO
→ EXEC CICS RETURN TRANSID('CU00') COMMAREA(CARDDEMO-COMMAREA)
```

CICS commands: RETURN TRANSID, XCTL ×3, SEND MAP (ERASE / no ERASE), RECEIVE MAP, STARTBR, READNEXT, READPREV, ENDBR. No HANDLE CONDITION / HANDLE ABEND — all file conditions via `RESP`/`RESP2`.

## 4. Transaction Catalogue & User Journeys (`transaction_catalog.json`)

| Journey | Steps |
|---|---|
| UJ-01 Browse | CA00 option 1 → CU00 shows first 10 users (page 1) |
| UJ-02 Search | Type id in Search User ID + ENTER → list starts at first key ≥ id; field cleared |
| UJ-03 Page | PF8 forward / PF7 backward; boundary messages at top/bottom |
| UJ-04 Update | Type U/u beside a row + ENTER → CU02 (COUSR02C) with selected id |
| UJ-05 Delete | Type D/d beside a row + ENTER → CU03 (COUSR03C) with selected id |
| UJ-06 Exit | PF3 → CA00 (COADM01C) |

## 5. Business Rule Catalogue (`business_rules.json`)

29 rules (BR-CU00-001…029) in categories Session, Navigation, Validation, Selection, Search, Paging, Display, Data, Error; each with condition, action and source line range. Key rules:

- **Selection**: first non-blank `SELnnnn` in screen order wins; `U/u` → CU02, `D/d` → CU03, other → "Invalid selection. Valid values are U and D".
- **Search**: blank → LOW-VALUES (start of file); else GTEQ positioning on the entered id.
- **Paging**: 10 rows; PF8 starts at saved last key and discards one READNEXT; PF7 starts at saved first key, discards one READPREV, fills rows 10→1; forward look-ahead READNEXT sets NEXT-PAGE flag; page number computed per BR-018/019/021.
- **Guards**: PF7 at page ≤ 1 → "You are already at the top of the page..."; PF8 with no next page → "You are already at the bottom of the page...".
- **Errors**: NOTFND/ENDFILE → boundary messages; other RESP → `DISPLAY RESP/REAS`, "Unable to lookup User...".

**Legacy quirks to preserve or consciously deviate from** (Q-CU00-01…09): misleading "top of the page" message on PF8 with blank last key; double SEND within one task; boundary keys not refreshed on partial pages; implicit GTEQ; EBCDIC collation; unchecked RECEIVE RESP; **no admin authorization check inside COUSR00C**; dead working storage; invalid-selection message can be overwritten.

## 6. Data Entity Catalogue (`entity_model.json`)

`UserSecurity` (USRSEC, CSUSR01Y): `SEC-USR-ID X(8)` PK · `SEC-USR-FNAME X(20)` · `SEC-USR-LNAME X(20)` · `SEC-USR-PWD X(8)` (never displayed) · `SEC-USR-TYPE X(1)` {A=Admin,U=User} · `SEC-USR-FILLER X(23)`. CU00 CRUD = **R** (browse). Other online users of USRSEC: COSGN00C (R), COUSR01C (C), COUSR02C (U), COUSR03C (D).

## 7. Navigation Flow (`navigation_flow.json`)

```mermaid
flowchart LR
  CC00[COSGN00C Sign-on] -->|admin| CA00[COADM01C Admin menu]
  CA00 -->|opt 1| CU00[COUSR00C List users]
  CU00 -->|ENTER/PF7/PF8| CU00
  CU00 -->|PF3| CA00
  CU00 -->|U| CU02[COUSR02C Update]
  CU00 -->|D| CU03[COUSR03C Delete]
  CU02 -->|PF3| CU00
  CU03 -->|PF3| CU00
  CU00 -->|no COMMAREA| CC00
```

## 8. Batch Interaction, Error Handling & Interfaces (`integration_inventory.json`)

- **Batch**: `DUSRSECJ` (IEFBR14 → IEBGENER → IDCAMS DEFINE/REPRO) creates and loads USRSEC; `CLOSEFIL`/`OPENFIL` close/open USRSEC in CICS (sync point: CU00 shows "Unable to lookup User..." while closed); `ESDSRRDS` builds ESDS/RRDS copies (not used by CU00).
- **Error handling**: RESP-based only; no ABEND handlers; 8 user-facing messages catalogued.
- **Interfaces**: only the CARDDEMO-COMMAREA contract with COADM01C, COUSR02C, COUSR03C, COSGN00C. No external services, MQ or DB2.

## 9. Modernization Readiness (`modernization_metadata.json`)

**Readiness: HIGH** — single KSDS browse, no external integrations, small rule set.

| Legacy | Target hint |
|---|---|
| BMS COUSR0A | React page `/admin/users` (search box, 10-row table with U/D actions, pager, message bar, PF-key bar) |
| VSAM browse + COMMAREA keys | `GET /api/admin/users` keyset paging (`startId` / `after` / `before`), page size 10, `hasNext` |
| USRSEC KSDS | PostgreSQL `user_security` (PK `user_id`) |
| COMMAREA session | JWT claims; admin role enforced server-side (fixes Q-CU00-07) |

Risks: collation (EBCDIC vs PostgreSQL C), faithful reproduction of skip/look-ahead paging and message quirks, server-side authorization.

**Note — existing target in repo:** a modern CU00 port already exists (`carddemo-online-api/.../useradmin/`, `carddemo-online-ui/src/pages/UserListPage.tsx`, `docs/online/CU00.md`, MIGRATION-PLAN E3, PR #59 merged). Downstream stages should treat it as the baseline to validate/extend rather than regenerate blindly.

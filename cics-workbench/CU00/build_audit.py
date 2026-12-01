"""Phase 4 Validation and Security Auditor for CU00 (skill target-validation). Results recorded from this run."""
import json
from pathlib import Path
out = Path(__file__).parent / "output"
a = json.loads((out / "analysis.json").read_text())
g = json.loads((out / "transaction-groups.json").read_text())
R = lambda id, area, check, status, evidence: dict(id=id, area=area, check=check, status=status, evidence=evidence)
bms = {f["name"]: f["length"] for f in a["screens"][0]["fields"]}
results = [
 R("V01","Transaction coverage","CU00 mapped to REST endpoint","PASS","GET /api/admin/users (UserAdminController.list)"),
 R("V02","Transaction coverage","CU00 mapped to UI route","PASS","React /admin/users (App.tsx:55, RequireAdmin)"),
 R("V03","Field parity","BMS lengths = DB/UI lengths (USRID 8, FNAME 20, LNAME 20, UTYPE 1, USRIDIN 8, SEL 1)",
   "PASS" if (bms["USRID01"],bms["FNAME01"],bms["LNAME01"],bms["UTYPE01"],bms["USRIDIN"],bms["SEL0001"])==(8,20,20,1,8,1) else "FAIL",
   "V3__user_security.sql CHAR(8)/CHAR(20)/CHAR(20)/CHAR(1); UserListPage maxLength 8 / 1"),
 R("V04","Field parity","All 6 CSUSR01Y fields mapped","PASS","schema-map.json coverage 6/6"),
 R("V05","Behaviour","BR-CU00-01..05, 07..16 covered by tests","PASS","UserAdminIntegrationTest (9 tests, mvn EXIT=0), UserAdminPages.test.tsx (8 tests passed)"),
 R("V08","Behaviour","BR-CU00-06: invalid selection shows message AND still browses from USRIDIN (page 1)","FAIL",
   "COUSR00C.cbl:212-229 falls through to PROCESS-PAGE-FORWARD; UserListPage.tsx enter() returns after setError without load(); UserAdminPages.test.tsx:83 checks only the message"),
 R("V06","Data migration","USRSEC seed count + checksum","PASS","10 = 10, md5 aaac3f2975bfbed20240e98595f5223e both sides (database/validation_plan.md)"),
 R("V07","Data migration","000_master_migration.sql runs on PostgreSQL 15","PASS","applied with ON_ERROR_STOP=1 to postgres:15-alpine"),
 R("S01","Security","API route has auth middleware","PASS","SecurityConfig.java:44 hasRole(\"ADMIN\") on /api/admin/users/**"),
 R("S02","Security","Parameterized SQL only","PASS","UserAdminService uses JdbcTemplate ? binds; no user input concatenated"),
 R("S03","Security","No hardcoded secrets","PASS","JWT_SECRET/DB_PASSWORD from env; dev secrets only in application-dev.yml (dev profile)"),
 R("S04","Security","Password never returned by CU00","PASS","SELECT list excludes password_hash; test CU02_CU03_..._never_returns_password"),
 R("S05","Security","RACF role mapping","WARN","No RACF profiles in repo; mapped from SEC-USR-TYPE A→ADMIN, U→USER (AuthController.java:63)"),
 R("S06","Security","Legacy CU00 has no in-program admin check","WARN","CSD RESSEC(NO) CMDSEC(NO); fixed in target by server-side role check"),
 R("Q01","UI quality","Functional components, TS strict, labelled inputs, lint+typecheck","PASS","tsconfig strict; npm run lint && typecheck EXIT=0; aria-label per selection input"),
 R("Q02","UI quality","Angular track (ReactiveForms, lazy routes)","WARN","Angular not built in this repo (React-only target); specified in target-specification.md"),
 R("D01","Database quality","Table has SERIAL/identity PRIMARY KEY","FAIL","Existing public.user_security uses natural PK user_id CHAR(8); workbench DDL adds user_security_id identity PK + UNIQUE(user_id)"),
 R("D02","Database quality","created_at / updated_at audit columns","WARN","Missing in V3__user_security.sql; present in workbench database/schema.sql"),
 R("D03","Database quality","Explicit NOT NULL on all columns","PASS","all columns NOT NULL"),
 R("D04","Database quality","Collation parity","WARN","Target sorts with COLLATE \"C\" (ASCII); host KSDS uses EBCDIC order — differs when IDs mix letters and digits (documented in docs/online/CU00.md)"),
]
summ = {s: sum(r["status"] == s for r in results) for s in ("PASS", "WARN", "FAIL")}
report = {"agent": "validation-auditor", "transaction": "CU00", "generated_at": a["generated_at"], "summary": summ,
          "transaction_coverage": {"total": 1, "mapped": 1, "coverage_pct": 100},
          "quality_gate": "FAIL" if summ["FAIL"] else ("WARN" if summ["WARN"] else "PASS"),
          "gate_effect": "Phase 5 Target Builder blocked until V08 is fixed and D01 is resolved or waived", "results": results}
(out / "audit-report.json").write_text(json.dumps(report, indent=2) + "\n")
md = ["# Audit Report — CU00 / COUSR00C", "",
      f"Quality gate: **{report['quality_gate']}** — PASS {summ['PASS']}, WARN {summ['WARN']}, FAIL {summ['FAIL']}. Transaction coverage 1/1 (100 %).", "",
      f"{report['gate_effect']}. Remediation for V08: in `UserListPage.enter()` call `load(startInput, 1)` after setting the invalid-selection message (keeping the message), and extend the test to assert the refreshed page. Remediation for D01/D02: adopt `database/schema.sql` (identity PK, UNIQUE `user_id`, audit columns) as a new Flyway migration, or waive D01 because the KSDS key is the natural business key.", "",
      "| ID | Area | Check | Status | Evidence |", "|---|---|---|---|---|"]
md += [f"| {r['id']} | {r['area']} | {r['check']} | {r['status']} | {r['evidence']} |" for r in results]
md += ["", "## OWASP Top 10 (CU00 scope)", "", "| Risk | Status | Evidence |", "|---|---|---|",
       "| A01 Broken access control | PASS | ADMIN role on API + RequireAdmin route |",
       "| A02 Cryptographic failures | PASS | Passwords bcrypt-hashed; CU00 never returns them |",
       "| A03 Injection | PASS | Bound parameters only |",
       "| A04 Insecure design | PASS | Stateless REST cursors instead of COMMAREA |",
       "| A05 Misconfiguration | WARN | Dev secrets file must never be enabled outside dev |",
       "| A06 Vulnerable components | WARN | Run `npm audit` / dependency check in CI (not configured for online app) |",
       "| A07 Auth failures | PASS | JWT with 60 min TTL |",
       "| A08–A10 | n/a | No image pipeline, logging and outbound calls out of CU00 scope |"]
(out / "audit-report.md").write_text("\n".join(md) + "\n")
print(summ, report["quality_gate"])

"""Stage 4 (02-requirement-specification-agent): requirements for CU00 derived from approved discovery artifacts."""
import json, os
from openpyxl import Workbook
from openpyxl.styles import Font
BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(BASE, "requirements")
D = lambda n: json.load(open(os.path.join(BASE, "discovery", n)))
rules = {r["id"]: r for r in D("business_rules.json")["rules"]}
quirks = {q["id"]: q for q in D("business_rules.json")["quirks"]}

def req(i, p, title, text, br=(), q=(), tx=("CU00",), ent=(), uj=(), accept=()):
    return {"id": f"{p}-CU00-{i:03d}", "title": title, "text": text, "rules": list(br), "quirks": list(q),
            "transactions": list(tx), "entities": list(ent), "journeys": list(uj), "acceptance": list(accept)}

BRQ = [
 req(1, "BRQ", "Admin-only user directory", "Only signed-on administrators (user type A) may list application users.", ["BR-CU00-001"], ["Q-CU00-07"], ent=["UserSecurity"]),
 req(2, "BRQ", "Find a user quickly", "An administrator can browse all users in key order and jump to a user id.", ["BR-CU00-009"], uj=["UJ-01", "UJ-02"]),
 req(3, "BRQ", "Hand off to maintenance", "From the list an administrator can open a user for update or delete.", ["BR-CU00-005", "BR-CU00-006", "BR-CU00-007"], tx=("CU00", "CU02", "CU03"), uj=["UJ-04", "UJ-05"]),
 req(4, "BRQ", "Credential confidentiality", "Passwords are never returned or displayed by the list.", ["BR-CU00-023"], ent=["UserSecurity"]),
]
FR = [
 req(1, "FR", "Session guard", "Unauthenticated access redirects to sign-on (CC00 equivalent); non-admin access is rejected (HTTP 403 / route guard).", ["BR-CU00-001", "BR-CU00-029"], ["Q-CU00-07"], ("CU00", "CC00"), accept=["No token -> /login", "user type U -> 403"]),
 req(2, "FR", "Initial list", "On entry show page 1: the first 10 users in ascending user id order, page number 1.", ["BR-CU00-002", "BR-CU00-010", "BR-CU00-017"], ent=["UserSecurity"], uj=["UJ-01"], accept=["10 rows, page=1, ascending ids"]),
 req(3, "FR", "Search from user id", "ENTER with a Search User ID lists from the first id >= the entered value (GTEQ); blank searches from the start; field is cleared after success; page resets to 1.", ["BR-CU00-009", "BR-CU00-010", "BR-CU00-011"], ["Q-CU00-04"], uj=["UJ-02"], accept=["search 'USER0003' starts at USER0003", "search 'B' starts at first id >= 'B'"]),
 req(4, "FR", "Page forward", "PF8 / Next shows the 10 users after the current last id; page +1; next-page availability by look-ahead.", ["BR-CU00-015", "BR-CU00-016", "BR-CU00-018", "BR-CU00-019"], uj=["UJ-03"]),
 req(5, "FR", "Page backward", "PF7 / Previous shows the 10 users before the current first id, displayed ascending; page -1 (minimum 1).", ["BR-CU00-013", "BR-CU00-020", "BR-CU00-021"], uj=["UJ-03"]),
 req(6, "FR", "Top boundary", "Previous on page <= 1 keeps the list and shows 'You are already at the top of the page...'.", ["BR-CU00-012"]),
 req(7, "FR", "Bottom boundary", "Next when no next page keeps the list and shows 'You are already at the bottom of the page...'.", ["BR-CU00-014"]),
 req(8, "FR", "Row selection", "Each row has a 1-char action input; first non-blank action in row order wins; U/u opens Update (CU02), D/d opens Delete (CU03) with the row's user id.", ["BR-CU00-005", "BR-CU00-006", "BR-CU00-007"], tx=("CU00", "CU02", "CU03"), uj=["UJ-04", "UJ-05"]),
 req(9, "FR", "Invalid selection", "Any other action code shows 'Invalid selection. Valid values are U and D' and refreshes the list.", ["BR-CU00-008"], ["Q-CU00-09"]),
 req(10, "FR", "Back", "PF3 / Back returns to the Admin menu (CA00).", ["BR-CU00-003"], tx=("CU00", "CA00"), uj=["UJ-06"]),
 req(11, "FR", "Invalid key", "Unsupported function keys show 'Invalid key pressed. Please see below...'.", ["BR-CU00-004"]),
 req(12, "FR", "Return from maintenance", "Back from CU02/CU03 returns to the user list.", [], tx=("CU02", "CU03", "CU00")),
]
SR = [
 req(1, "SR", "Page layout", "Header (Tran CU00, Prog COUSR00C, titles, date mm/dd/yy, time hh:mm:ss), title 'List Users', Page indicator, search box, 10-row table (Sel, User ID, First Name, Last Name, Type), instruction line, message bar, function-key bar.", ["BR-CU00-028"]),
 req(2, "SR", "Field definitions", "Search User ID max 8; Sel max 1 per row; User ID 8, First/Last Name 20, Type 1 (read-only).", []),
 req(3, "SR", "Keyboard parity", "Enter submits; F3/Escape back; F7/PageUp previous; F8/PageDown next; buttons for each.", ["BR-CU00-003"]),
 req(4, "SR", "Focus", "Focus returns to Search User ID after every response (BMS cursor on USRIDIN).", []),
 req(5, "SR", "Messages", "Single message bar (error styling) shows the latest message from the catalogue.", []),
]
DR = [
 req(1, "DR", "UserSecurity entity", "user_id CHAR(8) PK; first_name CHAR(20); last_name CHAR(20); password_hash (never exposed); user_type CHAR(1) in {A,U}; filler CHAR(23).", [], ent=["UserSecurity"]),
 req(2, "DR", "Read-only access", "CU00 performs keyed range reads only (no create/update/delete).", ["BR-CU00-024", "BR-CU00-025", "BR-CU00-026"], ent=["UserSecurity"]),
 req(3, "DR", "Ordering", "Order by user_id ascending using a deterministic byte collation; EBCDIC order is a documented deviation unless reproduced.", [], ["Q-CU00-05"], ent=["UserSecurity"]),
 req(4, "DR", "Data load", "Seed data equivalent to DUSRSECJ (10 users) available for tests.", [], ent=["UserSecurity"]),
]
IR = [
 req(1, "IR", "List users API", "GET /api/admin/users?startId=&after=&before= -> {rows[{userId,firstName,lastName,userType}], firstKey, lastKey, hasNext, message}; page size 10.", ["BR-CU00-009", "BR-CU00-016", "BR-CU00-018", "BR-CU00-020", "BR-CU00-022"]),
 req(2, "IR", "Navigation contract", "Selected user id passed to CU02/CU03 routes (replaces CDEMO-CU00-USR-SELECTED); COMMAREA replaced by JWT claims and client paging state.", ["BR-CU00-006", "BR-CU00-007"], tx=("CU00", "CU02", "CU03")),
 req(3, "IR", "Error contract", "API errors return {code, message}; DB failure -> 500 with 'Unable to lookup User...'.", ["BR-CU00-027"]),
]
NFR = [
 req(1, "NFR", "Security", "JWT auth, admin role enforced server-side on API and route; passwords hashed and never serialised.", [], ["Q-CU00-07"]),
 req(2, "NFR", "Performance", "List response p95 < 300 ms for 100k users (keyset paging, PK index, LIMIT 11).", []),
 req(3, "NFR", "Logging/audit", "Log file-access errors with cause (replaces DISPLAY RESP/REAS); no PII/password in logs.", ["BR-CU00-027"]),
 req(4, "NFR", "Statelessness", "API is stateless; paging state carried by keys (scales horizontally).", []),
 req(5, "NFR", "Accessibility", "Keyboard-operable table and actions; labelled inputs.", []),
]
ER = [
 req(1, "ER", "Message catalogue", "Messages reproduced verbatim: " + "; ".join(D("business_rules.json")["messages"]), ["BR-CU00-004", "BR-CU00-008", "BR-CU00-012", "BR-CU00-014", "BR-CU00-024", "BR-CU00-025", "BR-CU00-026", "BR-CU00-027"]),
 req(2, "ER", "Empty result", "Search beyond the last id shows an empty list and 'You are at the top of the page...' (source behaviour of STARTBR NOTFND).", ["BR-CU00-024"], ["Q-CU00-01"]),
 req(3, "ER", "Unavailable store", "When the user store is unavailable (CLOSEFIL equivalent) show 'Unable to lookup User...' and keep the page usable.", ["BR-CU00-027"]),
]
DEV = [
 {"quirk": "Q-CU00-01", "decision": "Reproduce message text for NOTFND; PF8 with blank last key cannot occur in target (Next disabled until a page is loaded)."},
 {"quirk": "Q-CU00-02", "decision": "Not reproduced (single response per request)."},
 {"quirk": "Q-CU00-03", "decision": "Not reproduced; keys derived from rows actually returned."},
 {"quirk": "Q-CU00-04", "decision": "Reproduced (>= search)."},
 {"quirk": "Q-CU00-05", "decision": "Deviation: PostgreSQL C collation (ASCII); documented in docs/online/CU00.md."},
 {"quirk": "Q-CU00-06", "decision": "Not applicable (HTTP request validation)."},
 {"quirk": "Q-CU00-07", "decision": "Fixed: admin role enforced server-side."},
 {"quirk": "Q-CU00-08", "decision": "Dropped (dead storage)."},
 {"quirk": "Q-CU00-09", "decision": "Reproduced: invalid-selection message shown with refreshed list."},
]
JOURNEYS = [
 ("UJ-01 Browse users", "Admin menu -> User List -> page 1", "Empty store -> empty table + top message"),
 ("UJ-02 Search", "Type id + Enter -> list from first id >= value", "No match beyond last id -> empty + 'You are at the top of the page...'"),
 ("UJ-03 Page", "Next/Previous", "Boundaries -> 'already at the top/bottom' messages"),
 ("UJ-04 Update", "U beside row + Enter -> Update screen (CU02) -> Back -> list", "Invalid code -> message"),
 ("UJ-05 Delete", "D beside row + Enter -> Delete screen (CU03) -> Back -> list", "Invalid code -> message"),
 ("UJ-06 Exit", "F3 -> Admin menu", "No session -> sign-on"),
]
sections = {"business_requirements": BRQ, "functional_requirements": FR, "screen_requirements": SR, "data_requirements": DR,
            "integration_requirements": IR, "non_functional_requirements": NFR, "error_requirements": ER}
spec = {"workload": "CU00 List Users", "source_stage": "Discovery (APPROVED_DISCOVERY)", **sections, "quirk_decisions": DEV,
        "user_journeys": [{"id": j[0].split()[0], "name": j[0], "main": j[1], "alternate": j[2]} for j in JOURNEYS]}
json.dump(spec, open(os.path.join(OUT, "requirements_specification.json"), "w"), indent=2)

def table(items):
    s = "| ID | Title | Requirement | Rules | Quirks |\n|---|---|---|---|---|\n"
    for r in items:
        s += f"| {r['id']} | {r['title']} | {r['text']} | {', '.join(r['rules'])} | {', '.join(r['quirks'])} |\n"
    return s
def md(name, title, body):
    open(os.path.join(OUT, name), "w").write(f"# {title} — CU00 List Users\n\nDerived from approved discovery (`../discovery/`).\n\n{body}")
md("business_requirements.md", "Business Requirements", "Capability: Administration – User Security Management (DOM-SEC-ADMIN). Outcome: administrators find users and route them to maintenance.\n\n" + table(BRQ))
md("functional_requirements.md", "Functional Requirements", table(FR) + "\n## Acceptance criteria\n\n" + "".join(f"- {r['id']}: {'; '.join(r['acceptance'])}\n" for r in FR if r["acceptance"]))
md("screen_requirements.md", "Screen Requirements (BMS COUSR0A -> React)", table(SR) + "\n| BMS field | React element |\n|---|---|\n| USRIDIN | search text input (maxLength 8, autofocus) |\n| SEL0001-SEL0010 | per-row action input (maxLength 1) |\n| USRIDnn/FNAMEnn/LNAMEnn/UTYPEnn | table cells (read-only) |\n| PAGENUM | page indicator |\n| ERRMSG | message bar |\n| TRNNAME/PGMNAME/TITLE01/02/CURDATE/CURTIME | shared header |\n")
md("data_requirements.md", "Data Requirements", table(DR) + "\nSearch: user_id >= startId; paging: user_id > after (forward) / user_id < before (backward, DESC then reversed).\n")
md("integration_requirements.md", "Integration Requirements", table(IR))
md("non_functional_requirements.md", "Non-Functional Requirements", table(NFR))
md("business_rules_requirements.md", "Business Rules Requirements", table(ER) + "\n## Rule coverage\n\n| Rule | Name | Covered by |\n|---|---|---|\n" +
   "".join(f"| {rid} | {r['name']} | {', '.join(x['id'] for s in sections.values() for x in s if rid in x['rules']) or 'internal (no target equivalent)'} |\n" for rid, r in rules.items()) +
   "\n## Legacy quirk decisions\n\n| Quirk | Decision |\n|---|---|\n" + "".join(f"| {d['quirk']} | {d['decision']} |\n" for d in DEV))
md("user_journeys.md", "User Journeys", "| Journey | Main flow | Alternate / exception |\n|---|---|---|\n" + "".join(f"| {a} | {b} | {c} |\n" for a, b, c in JOURNEYS))

wb = Workbook(); ws = wb.active; ws.title = "Traceability"
ws.append(["Requirement", "Section", "Title", "Business rules", "Quirks", "Transactions", "Entities", "Journeys", "COBOL source"])
for c in ws[1]: c.font = Font(bold=True)
for sec, items in sections.items():
    for r in items:
        ws.append([r["id"], sec, r["title"], ", ".join(r["rules"]), ", ".join(r["quirks"]), ", ".join(r["transactions"]),
                   ", ".join(r["entities"]), ", ".join(r["journeys"]), "; ".join(rules[b]["source"] for b in r["rules"])])
ws2 = wb.create_sheet("RuleCoverage"); ws2.append(["Rule", "Name", "Requirements"])
for rid, r in rules.items():
    ws2.append([rid, r["name"], ", ".join(x["id"] for s in sections.values() for x in s if rid in x["rules"])])
wb.save(os.path.join(OUT, "traceability_matrix.xlsx"))
uncovered = [rid for rid in rules if not any(rid in x["rules"] for s in sections.values() for x in s)]
print("requirements:", sum(len(s) for s in sections.values()), "uncovered rules:", uncovered)

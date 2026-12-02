"""Stage 2 (02-legacy-discovery-agent) artifact generator for CU00 / COUSR00C / COUSR00."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from parse_bms import parse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../discovery"))
SRC_CBL, SRC_BMS, SRC_SMAP = "app/cbl/COUSR00C.cbl", "app/bms/COUSR00.bms", "app/cpy-bms/COUSR00.CPY"

def w(name, obj):
    with open(os.path.join(OUT, name), "w") as f:
        json.dump(obj, f, indent=2); f.write("\n")

bms = parse(os.path.join(ROOT, SRC_BMS))
fields = bms["fields"]

def ref(lines): return f"{SRC_CBL}:{lines}"

# ---------------------------------------------------------------- screen
named = [f for f in fields if f["name"]]
rows = []
for i in range(1, 11):
    n = f"{i:02d}"
    rows.append({"row": i, "screen_line": 9 + i,
                 "select": f"SEL00{n}", "user_id": f"USRID{n}", "first_name": f"FNAME{n}",
                 "last_name": f"LNAME{n}", "user_type": f"UTYPE{n}"})
screen_inventory = {
    "mapset": "COUSR00", "map": "COUSR0A", "source": SRC_BMS, "symbolic_map": SRC_SMAP,
    "transaction": "CU00", "program": "COUSR00C", "title": "List Users",
    "size": {"rows": 24, "cols": 80},
    "mapset_options": bms["mapset"],
    "field_counts": {"total_dfhmdf": len(fields), "named": len(named),
                     "input_unprotected": sum(f["input"] for f in fields),
                     "output_protected_named": sum(1 for f in named if not f["input"]),
                     "literal_labels": sum(f["kind"] == "label" for f in fields),
                     "stoppers": sum(f["kind"] == "stopper" for f in fields)},
    "regions": [
        {"region": "header", "lines": "1-2", "fields": ["TRNNAME", "TITLE01", "CURDATE", "PGMNAME", "TITLE02", "CURTIME"],
         "populated_by": "POPULATE-HEADER-INFO (COTTL01Y titles, CURRENT-DATE as mm/dd/yy and hh:mm:ss)"},
        {"region": "page_indicator", "lines": "4", "fields": ["PAGENUM"], "populated_by": "CDEMO-CU00-PAGE-NUM"},
        {"region": "search", "lines": "6", "fields": ["USRIDIN"], "notes": "Optional start key (8 chars). Cleared after a successful browse."},
        {"region": "list_grid", "lines": "8-19", "page_size": 10, "columns": ["Sel", "User ID", "First Name", "Last Name", "Type"], "rows": rows},
        {"region": "instructions", "lines": "21", "text": "Type 'U' to Update or 'D' to Delete a User from the list"},
        {"region": "message", "lines": "23", "fields": ["ERRMSG"], "notes": "RED, BRT, 78 chars; WS-MESSAGE"},
        {"region": "pf_key_bar", "lines": "24", "text": "ENTER=Continue  F3=Back  F7=Backward  F8=Forward"},
    ],
    "pf_keys": [
        {"key": "ENTER", "action": "Process selection (U/D) or (re)start browse at Search User ID", "paragraph": "PROCESS-ENTER-KEY"},
        {"key": "PF3", "action": "Back to Admin menu (XCTL COADM01C)", "paragraph": "RETURN-TO-PREV-SCREEN"},
        {"key": "PF7", "action": "Page backward", "paragraph": "PROCESS-PF7-KEY"},
        {"key": "PF8", "action": "Page forward", "paragraph": "PROCESS-PF8-KEY"},
        {"key": "OTHER", "action": "Error 'Invalid key pressed. Please see below...'", "paragraph": "MAIN-PARA"},
    ],
    "cursor_logic": "MOVE -1 TO USRIDINL before every SEND (symbolic cursor on Search User ID); SEND ... CURSOR.",
    "send_modes": {"ERASE": "default", "NO-ERASE": "boundary messages from PF7/PF8 ('already at the top/bottom')"},
    "fields": fields,
}
w("screen_inventory.json", screen_inventory)

# ---------------------------------------------------------------- transactions
transaction_catalog = {"transactions": [{
    "tranid": "CU00", "program": "COUSR00C", "mapset": "COUSR00", "map": "COUSR0A",
    "csd": {"group": "CARDDEMO", "transaction": "app/csd/CARDDEMO.CSD:449", "program": "app/csd/CARDDEMO.CSD:278",
            "mapset": "app/csd/CARDDEMO.CSD:157", "file": "app/csd/CARDDEMO.CSD:88 (USRSEC)",
            "profile": "DFHCICST", "language": "COBOL", "concurrency": "QUASIRENT"},
    "type": "pseudo-conversational inquiry/browse", "crud": "READ (browse)",
    "function": "List all users from USRSEC with paging and select a user for Update (CU02) or Delete (CU03)",
    "audience": "Administrator (entered from Admin menu CA00 / COADM01C option 1)",
    "entry_points": [
        {"from": "COADM01C (CA00) option 1 'User List (Security)'", "mechanism": "XCTL with CARDDEMO-COMMAREA, CDEMO-PGM-CONTEXT=0", "evidence": "app/cpy/COADM02Y.cpy:29; app/cbl/COADM01C.cbl:146"},
        {"from": "COUSR02C / COUSR03C PF3", "mechanism": "XCTL to CDEMO-FROM-PROGRAM (=COUSR00C)", "evidence": "app/cbl/COUSR02C.cbl:113-117; app/cbl/COUSR03C.cbl:112-116"},
        {"from": "Terminal re-entry", "mechanism": "RETURN TRANSID(CU00) COMMAREA", "evidence": ref("141-144")},
        {"from": "Direct entry without COMMAREA", "mechanism": "EIBCALEN=0 -> XCTL COSGN00C", "evidence": ref("110-112")}],
    "exit_points": [
        {"to": "COADM01C", "trigger": "PF3", "mechanism": "XCTL", "evidence": ref("125-127")},
        {"to": "COUSR02C (CU02 Update user)", "trigger": "ENTER with selection U/u", "mechanism": "XCTL; CDEMO-CU00-USR-SELECTED carried in COMMAREA", "evidence": ref("190-198")},
        {"to": "COUSR03C (CU03 Delete user)", "trigger": "ENTER with selection D/d", "mechanism": "XCTL", "evidence": ref("200-208")},
        {"to": "COSGN00C", "trigger": "EIBCALEN=0 or blank CDEMO-TO-PROGRAM", "mechanism": "XCTL", "evidence": ref("110-112, 508-510")},
        {"to": "CU00 (self)", "trigger": "every other path", "mechanism": "RETURN TRANSID COMMAREA", "evidence": ref("141-144")}],
    "commarea": {"copybook": "app/cpy/COCOM01Y.cpy", "extension": "CDEMO-CU00-INFO (USRID-FIRST X8, USRID-LAST X8, PAGE-NUM 9(8), NEXT-PAGE-FLG X, USR-SEL-FLG X, USR-SELECTED X8)", "evidence": ref("66-75")},
    "user_journeys": ["UJ-01 Browse users from the beginning", "UJ-02 Search from a user id", "UJ-03 Page forward/backward",
                      "UJ-04 Select user for update", "UJ-05 Select user for delete", "UJ-06 Return to admin menu"],
}]}
w("transaction_catalog.json", transaction_catalog)

# ---------------------------------------------------------------- business rules
R = lambda i, cat, name, cond, action, lines, kind="rule": {"id": f"BR-CU00-{i:03d}", "category": cat, "type": kind, "name": name, "condition": cond, "action": action, "source": ref(lines)}
rules = [
    R(1, "Session", "No COMMAREA means not signed on", "EIBCALEN = 0", "XCTL COSGN00C (sign-on)", "110-112"),
    R(2, "Session", "First entry vs re-entry", "NOT CDEMO-PGM-REENTER", "Set REENTER, clear map, browse from beginning (PROCESS-ENTER-KEY) and SEND", "115-119"),
    R(3, "Navigation", "AID key dispatch", "EIBAID", "ENTER->PROCESS-ENTER-KEY, PF3->COADM01C, PF7->backward, PF8->forward", "122-131"),
    R(4, "Validation", "Invalid AID key", "EIBAID not ENTER/PF3/PF7/PF8", "WS-ERR-FLG='Y'; message CCDA-MSG-INVALID-KEY 'Invalid key pressed. Please see below...'; SEND", "132-136"),
    R(5, "Selection", "First selected row wins", "SEL0001..SEL0010 scanned in screen order; first not SPACES/LOW-VALUES", "Save selection code and that row's USRIDnn into CDEMO-CU00-USR-SEL-FLG / -USR-SELECTED; none -> both SPACES", "151-183"),
    R(6, "Selection", "Update action", "Selection code 'U' or 'u' with a non-blank user id", "XCTL COUSR02C with FROM-TRANID=CU00, FROM-PROGRAM=COUSR00C, PGM-CONTEXT=0", "185-198"),
    R(7, "Selection", "Delete action", "Selection code 'D' or 'd' with a non-blank user id", "XCTL COUSR03C (same COMMAREA settings)", "200-208"),
    R(8, "Validation", "Invalid selection code", "Selection code not U/u/D/d", "Message 'Invalid selection. Valid values are U and D'; browse still re-runs (message may be overwritten by a boundary message)", "209-214"),
    R(9, "Search", "Search start key", "USRIDIN blank or LOW-VALUES", "Start key = LOW-VALUES (beginning of file); else start key = USRIDIN (GTEQ positioning)", "218-222"),
    R(10, "Paging", "ENTER restarts page counter", "ENTER", "CDEMO-CU00-PAGE-NUM = 0 then PROCESS-PAGE-FORWARD (page becomes 1)", "227-228"),
    R(11, "Search", "Clear search on success", "NOT ERR-FLG-ON after browse", "USRIDIN output cleared", "229-231, 328"),
    R(12, "Paging", "PF7 top-of-list guard", "CDEMO-CU00-PAGE-NUM <= 1", "Message 'You are already at the top of the page...', SEND without ERASE", "248-255"),
    R(13, "Paging", "PF7 start key", "PF7", "Start key = CDEMO-CU00-USRID-FIRST (LOW-VALUES if blank); NEXT-PAGE-FLG='Y'", "239-245"),
    R(14, "Paging", "PF8 bottom-of-list guard", "NEXT-PAGE-NO", "Message 'You are already at the bottom of the page...', SEND without ERASE", "268-277"),
    R(15, "Paging", "PF8 start key", "PF8", "Start key = CDEMO-CU00-USRID-LAST (HIGH-VALUES if blank)", "262-266"),
    R(16, "Paging", "Forward skip of current last key", "Forward browse not triggered by ENTER/PF7/PF3 (i.e. PF8)", "One READNEXT discarded so the page starts after the previous last key (STARTBR positions at key GTEQ)", "288-290"),
    R(17, "Paging", "Page size", "Browse", "At most 10 users per page; rows 1-10 cleared before refill when the first read succeeds", "292-306, 346-350"),
    R(18, "Paging", "Forward look-ahead for next page", "10 rows filled and not EOF", "PAGE-NUM+1; one extra READNEXT: found -> NEXT-PAGE-FLG='Y' else 'N'", "308-316", "calculation"),
    R(19, "Paging", "Forward partial page", "EOF before 10 rows", "NEXT-PAGE-FLG='N'; PAGE-NUM+1 only if at least one row was read (WS-IDX > 1)", "317-323", "calculation"),
    R(20, "Paging", "Backward skip and reverse fill", "PF7", "One READPREV discarded (current first key), rows filled from 10 down to 1 via READPREV", "342-360"),
    R(21, "Paging", "Backward page number", "After backward fill, look-ahead READPREV", "If more records before and PAGE-NUM>1: PAGE-NUM-1; else PAGE-NUM=1", "362-372", "calculation"),
    R(22, "Paging", "Page boundary keys", "Row 1 / row 10 populated", "Row 1 user id -> CDEMO-CU00-USRID-FIRST; row 10 user id -> CDEMO-CU00-USRID-LAST", "386-438"),
    R(23, "Display", "Columns shown", "Each USRSEC record", "Show SEC-USR-ID, SEC-USR-FNAME, SEC-USR-LNAME, SEC-USR-TYPE; password never displayed", "386-438"),
    R(24, "Data", "Browse boundary - start not found", "STARTBR RESP NOTFND", "EOF; message 'You are at the top of the page...'; SEND", "600-606"),
    R(25, "Data", "Browse boundary - end of file", "READNEXT RESP ENDFILE", "EOF; message 'You have reached the bottom of the page...'; SEND", "634-640"),
    R(26, "Data", "Browse boundary - start of file", "READPREV RESP ENDFILE", "EOF; message 'You have reached the top of the page...'; SEND", "668-674"),
    R(27, "Error", "File error", "STARTBR/READNEXT/READPREV RESP other", "DISPLAY RESP/REAS; WS-ERR-FLG='Y'; message 'Unable to lookup User...'; SEND", "607-613, 641-647, 675-681"),
    R(28, "Display", "Header", "Every SEND", "Titles from COTTL01Y, TRNNAME=CU00, PGMNAME=COUSR00C, date mm/dd/yy, time hh:mm:ss", "562-581"),
    R(29, "Navigation", "Default back target", "CDEMO-TO-PROGRAM blank on RETURN-TO-PREV-SCREEN", "Use COSGN00C; set FROM-TRANID/FROM-PROGRAM; PGM-CONTEXT=0; XCTL", "506-517"),
]
quirks = [
    {"id": "Q-CU00-01", "desc": "PF8 with blank CDEMO-CU00-USRID-LAST starts at HIGH-VALUES -> STARTBR NOTFND -> message reads 'You are at the top of the page...' although the user paged forward.", "source": ref("262-264, 600-606")},
    {"id": "Q-CU00-02", "desc": "Boundary/error paragraphs PERFORM SEND-USRLST-SCREEN and the caller sends again; one task can issue two SEND MAP commands (last one wins on the terminal).", "source": ref("600-613, 325-329")},
    {"id": "Q-CU00-03", "desc": "CDEMO-CU00-USRID-FIRST/LAST are set only when row 1/row 10 are populated; a partial page keeps the previous boundary key.", "source": ref("386-438")},
    {"id": "Q-CU00-04", "desc": "STARTBR has GTEQ commented out; CICS default positioning is GTEQ, so a search key that does not exist starts at the next higher key.", "source": ref("588-595")},
    {"id": "Q-CU00-05", "desc": "Key ordering follows EBCDIC collation (letters sort before digits); an ASCII/UTF-8 target orders digits first.", "source": "app/jcl/DUSRSECJ.jcl KEYS(8,0)"},
    {"id": "Q-CU00-06", "desc": "RECEIVE MAP RESP/RESP2 captured but never checked (MAPFAIL tolerated).", "source": ref("549-557")},
    {"id": "Q-CU00-07", "desc": "No user-type (admin) authorization check in COUSR00C itself; access control relies on reaching CU00 via the admin menu.", "source": ref("98-144")},
    {"id": "Q-CU00-08", "desc": "Dead working storage: WS-USER-DATA table (USER-NAME X25), WS-REC-COUNT, WS-PAGE-NUM are never referenced.", "source": ref("52-64")},
    {"id": "Q-CU00-09", "desc": "Invalid selection message is set but the browse still runs; a later boundary message can overwrite it.", "source": ref("209-228")},
]
w("business_rules.json", {"program": "COUSR00C", "rules": rules, "quirks": quirks,
   "messages": sorted({"Invalid key pressed. Please see below...", "Invalid selection. Valid values are U and D",
                       "You are already at the top of the page...", "You are already at the bottom of the page...",
                       "You are at the top of the page...", "You have reached the bottom of the page...",
                       "You have reached the top of the page...", "Unable to lookup User..."})})

# ---------------------------------------------------------------- entities
entity_model = {"entities": [{
    "name": "UserSecurity", "vsam_file": "USRSEC", "dataset": "AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS",
    "organization": "KSDS", "key": {"offset": 0, "length": 8, "field": "SEC-USR-ID"}, "record_length": 80,
    "copybook": "app/cpy/CSUSR01Y.cpy", "defined_by": "app/jcl/DUSRSECJ.jcl (IDCAMS DEFINE CLUSTER KEYS(8,0) RECORDSIZE(80,80))",
    "fields": [
        {"name": "SEC-USR-ID", "pic": "X(08)", "offset": 0, "length": 8, "key": True, "used_by_cu00": "read/display"},
        {"name": "SEC-USR-FNAME", "pic": "X(20)", "offset": 8, "length": 20, "used_by_cu00": "display"},
        {"name": "SEC-USR-LNAME", "pic": "X(20)", "offset": 28, "length": 20, "used_by_cu00": "display"},
        {"name": "SEC-USR-PWD", "pic": "X(08)", "offset": 48, "length": 8, "used_by_cu00": "not displayed (sensitive)"},
        {"name": "SEC-USR-TYPE", "pic": "X(01)", "offset": 56, "length": 1, "domain": {"A": "Admin", "U": "User"}, "used_by_cu00": "display"},
        {"name": "SEC-USR-FILLER", "pic": "X(23)", "offset": 57, "length": 23, "used_by_cu00": "none"}],
    "access_by_cu00": ["STARTBR", "READNEXT", "READPREV", "ENDBR"], "crud": "R",
    "other_online_users": {"COSGN00C": "READ (sign-on)", "COUSR01C": "WRITE", "COUSR02C": "READ UPDATE / REWRITE", "COUSR03C": "READ UPDATE / DELETE", "COADM01C/COMEN01C": "declared only"},
    "existing_target_mapping": "carddemo-online-api/src/main/resources/db/migration/V3__user_security.sql (table user_security)"},
  {"name": "CardDemoCommarea", "kind": "transient (navigation state)", "copybook": "app/cpy/COCOM01Y.cpy + CDEMO-CU00-INFO",
   "fields_used": ["CDEMO-FROM-TRANID", "CDEMO-FROM-PROGRAM", "CDEMO-TO-PROGRAM", "CDEMO-PGM-CONTEXT", "CDEMO-CU00-USRID-FIRST", "CDEMO-CU00-USRID-LAST", "CDEMO-CU00-PAGE-NUM", "CDEMO-CU00-NEXT-PAGE-FLG", "CDEMO-CU00-USR-SEL-FLG", "CDEMO-CU00-USR-SELECTED"]}],
  "copybooks": {"COCOM01Y": "COMMAREA", "COUSR00": "BMS symbolic map COUSR0AI/COUSR0AO", "COTTL01Y": "screen titles", "CSDAT01Y": "date/time work fields", "CSMSG01Y": "common messages", "CSUSR01Y": "USRSEC record", "DFHAID": "AID keys", "DFHBMSCA": "BMS attributes"},
  "db2": [], "ims": [], "mq": []}
w("entity_model.json", entity_model)

# ---------------------------------------------------------------- navigation
navigation_flow = {"nodes": [
    {"id": "COSGN00C", "tranid": "CC00", "screen": "COSGN0A", "role": "Sign-on"},
    {"id": "COADM01C", "tranid": "CA00", "screen": "COADM1A", "role": "Admin menu"},
    {"id": "COUSR00C", "tranid": "CU00", "screen": "COUSR0A", "role": "List users"},
    {"id": "COUSR02C", "tranid": "CU02", "screen": "COUSR2A", "role": "Update user"},
    {"id": "COUSR03C", "tranid": "CU03", "screen": "COUSR3A", "role": "Delete user"}],
  "edges": [
    {"from": "COSGN00C", "to": "COADM01C", "trigger": "admin sign-on", "type": "XCTL"},
    {"from": "COADM01C", "to": "COUSR00C", "trigger": "option 1", "type": "XCTL"},
    {"from": "COUSR00C", "to": "COUSR00C", "trigger": "ENTER/PF7/PF8/invalid key", "type": "RETURN TRANSID(CU00)"},
    {"from": "COUSR00C", "to": "COADM01C", "trigger": "PF3", "type": "XCTL"},
    {"from": "COUSR00C", "to": "COUSR02C", "trigger": "ENTER + 'U'", "type": "XCTL", "payload": "CDEMO-CU00-USR-SELECTED"},
    {"from": "COUSR00C", "to": "COUSR03C", "trigger": "ENTER + 'D'", "type": "XCTL", "payload": "CDEMO-CU00-USR-SELECTED"},
    {"from": "COUSR02C", "to": "COUSR00C", "trigger": "PF3 (FROM-PROGRAM)", "type": "XCTL"},
    {"from": "COUSR03C", "to": "COUSR00C", "trigger": "PF3 (FROM-PROGRAM)", "type": "XCTL"},
    {"from": "COUSR00C", "to": "COSGN00C", "trigger": "EIBCALEN=0", "type": "XCTL"}],
  "state_machine": {"states": ["INITIAL_ENTRY", "LIST_DISPLAYED", "TOP_BOUNDARY", "BOTTOM_BOUNDARY", "ERROR", "EXIT"],
    "transitions": [
        ["INITIAL_ENTRY", "auto", "LIST_DISPLAYED"], ["LIST_DISPLAYED", "ENTER", "LIST_DISPLAYED|EXIT(U/D)"],
        ["LIST_DISPLAYED", "PF8 & NEXT-PAGE-YES", "LIST_DISPLAYED"], ["LIST_DISPLAYED", "PF8 & NEXT-PAGE-NO", "BOTTOM_BOUNDARY"],
        ["LIST_DISPLAYED", "PF7 & PAGE>1", "LIST_DISPLAYED"], ["LIST_DISPLAYED", "PF7 & PAGE<=1", "TOP_BOUNDARY"],
        ["*", "PF3", "EXIT"], ["*", "other AID", "ERROR"], ["*", "file error", "ERROR"]]},
  "mermaid": "flowchart LR\n  CC00[COSGN00C Sign-on] -->|admin| CA00[COADM01C Admin menu]\n  CA00 -->|opt 1| CU00[COUSR00C List users]\n  CU00 -->|ENTER/PF7/PF8| CU00\n  CU00 -->|PF3| CA00\n  CU00 -->|U| CU02[COUSR02C Update]\n  CU00 -->|D| CU03[COUSR03C Delete]\n  CU02 -->|PF3| CU00\n  CU03 -->|PF3| CU00\n  CU00 -->|no COMMAREA| CC00"}
w("navigation_flow.json", navigation_flow)

# ---------------------------------------------------------------- dependencies
paragraphs = {
    "MAIN-PARA": ["RETURN-TO-PREV-SCREEN", "PROCESS-ENTER-KEY", "SEND-USRLST-SCREEN", "RECEIVE-USRLST-SCREEN", "PROCESS-PF7-KEY", "PROCESS-PF8-KEY"],
    "PROCESS-ENTER-KEY": ["PROCESS-PAGE-FORWARD"],
    "PROCESS-PF7-KEY": ["PROCESS-PAGE-BACKWARD", "SEND-USRLST-SCREEN"],
    "PROCESS-PF8-KEY": ["PROCESS-PAGE-FORWARD", "SEND-USRLST-SCREEN"],
    "PROCESS-PAGE-FORWARD": ["STARTBR-USER-SEC-FILE", "READNEXT-USER-SEC-FILE", "INITIALIZE-USER-DATA", "POPULATE-USER-DATA", "ENDBR-USER-SEC-FILE", "SEND-USRLST-SCREEN"],
    "PROCESS-PAGE-BACKWARD": ["STARTBR-USER-SEC-FILE", "READPREV-USER-SEC-FILE", "INITIALIZE-USER-DATA", "POPULATE-USER-DATA", "ENDBR-USER-SEC-FILE", "SEND-USRLST-SCREEN"],
    "SEND-USRLST-SCREEN": ["POPULATE-HEADER-INFO"],
    "STARTBR-USER-SEC-FILE": ["SEND-USRLST-SCREEN"], "READNEXT-USER-SEC-FILE": ["SEND-USRLST-SCREEN"], "READPREV-USER-SEC-FILE": ["SEND-USRLST-SCREEN"],
    "POPULATE-USER-DATA": [], "INITIALIZE-USER-DATA": [], "RETURN-TO-PREV-SCREEN": [], "RECEIVE-USRLST-SCREEN": [], "POPULATE-HEADER-INFO": [], "ENDBR-USER-SEC-FILE": []}
dependency_graph = {
    "programs": {"COUSR00C": {"xctl_to": ["COADM01C", "COUSR02C", "COUSR03C", "COSGN00C"], "xctl_from": ["COADM01C", "COUSR02C", "COUSR03C"],
                               "link": [], "call": [], "files": ["USRSEC"], "maps": ["COUSR00/COUSR0A"],
                               "copybooks": list(entity_model["copybooks"].keys())}},
    "cics_commands": [
        {"cmd": "RETURN TRANSID COMMAREA", "line": 141}, {"cmd": "XCTL", "lines": [197, 207, 515]},
        {"cmd": "SEND MAP ERASE CURSOR", "line": 529}, {"cmd": "SEND MAP CURSOR", "line": 537}, {"cmd": "RECEIVE MAP", "line": 551},
        {"cmd": "STARTBR", "line": 588}, {"cmd": "READNEXT", "line": 621}, {"cmd": "READPREV", "line": 655}, {"cmd": "ENDBR", "line": 689}],
    "paragraph_call_graph": paragraphs,
    "batch_jobs": {"DUSRSECJ": "defines/loads USRSEC KSDS", "CLOSEFIL": "CEMT SET FIL(USRSEC) CLO", "OPENFIL": "CEMT SET FIL(USRSEC) OPE", "ESDSRRDS": "builds USRSEC ESDS/RRDS variants from USRSEC.PS"}}
w("dependency_graph.json", dependency_graph)

# ---------------------------------------------------------------- integrations
w("integration_inventory.json", {
    "external_calls": [], "mq": [], "db2": [], "ims": [], "web_services": [], "link_programs": [],
    "cics_resources": [{"type": "TRANSACTION", "name": "CU00"}, {"type": "PROGRAM", "name": "COUSR00C"}, {"type": "MAPSET", "name": "COUSR00"}, {"type": "FILE", "name": "USRSEC", "ops": "BROWSE/READ"}],
    "batch_interactions": [
        {"job": "app/jcl/DUSRSECJ.jcl", "relation": "creates and loads USRSEC (IEFBR14 -> IEBGENER -> IDCAMS DEFINE/REPRO) consumed by CU00"},
        {"job": "app/jcl/CLOSEFIL.jcl / OPENFIL.jcl", "relation": "sync point: USRSEC closed/opened in CICS around batch processing; CU00 browse fails ('Unable to lookup User...') while closed"},
        {"job": "app/jcl/ESDSRRDS.jcl", "relation": "derives USRSEC ESDS/RRDS from USRSEC.PS (not used by CU00)"}],
    "interface_contracts": [{"name": "CARDDEMO-COMMAREA", "direction": "in/out", "partners": ["COADM01C", "COUSR02C", "COUSR03C", "COSGN00C"], "key_fields": ["CDEMO-CU00-USR-SELECTED", "CDEMO-FROM-PROGRAM", "CDEMO-PGM-CONTEXT"]}]})

# ---------------------------------------------------------------- metadata / readiness
w("modernization_metadata.json", {
    "application": "CardDemo", "workload": "CU00 List Users", "sources": [SRC_CBL, SRC_BMS, SRC_SMAP],
    "metrics": {"cobol_loc": sum(1 for _ in open(os.path.join(ROOT, SRC_CBL))), "bms_loc": sum(1 for _ in open(os.path.join(ROOT, SRC_BMS))),
                "paragraphs": len(paragraphs), "cics_commands": 9, "business_rules": len(rules), "quirks": len(quirks),
                "screen_fields": len(fields), "input_fields": screen_inventory["field_counts"]["input_unprotected"]},
    "complexity": "Low-Medium (single VSAM KSDS browse, no DB2/MQ/LINK, keyed paging state in COMMAREA)",
    "target_mapping_hint": {"ui": "React page /admin/users (table, search box, row actions, pager)", "api": "GET /api/admin/users?startId|after|before (keyset paging, page size 10)",
                            "db": "PostgreSQL table user_security (PK user_id)", "state": "COMMAREA -> JWT claims + client cursor state"},
    "existing_target_in_repo": {"api": "carddemo-online-api/src/main/java/com/carddemo/useradmin/", "ui": "carddemo-online-ui/src/pages/UserListPage.tsx",
                                "doc": "docs/online/CU00.md", "migration_plan": "docs/MIGRATION-PLAN.md E3 (PR #59, merged)"},
    "readiness": {"score": "HIGH", "blockers": [], "risks": ["EBCDIC vs C collation ordering (Q-CU00-05)", "Message quirk on PF8 with blank last key (Q-CU00-01)", "Authorization must be enforced server-side (Q-CU00-07)", "Stateless keyset paging must reproduce skip/look-ahead semantics (BR-CU00-016..021)"]}})
print("discovery artifacts written to", OUT)

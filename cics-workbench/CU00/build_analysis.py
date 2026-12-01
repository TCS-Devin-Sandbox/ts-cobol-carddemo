"""Phase 1 Legacy Agent: deterministic inventory of CU00 / COUSR00C from app/ sources."""
import json, re, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "app"
CBL = APP / "cbl" / "COUSR00C.cbl"
BMS = APP / "bms" / "COUSR00.bms"
CSD = APP / "csd" / "CARDDEMO.CSD"
JCL = APP / "jcl" / "DUSRSECJ.jcl"
SRC = lambda p: str(p.relative_to(ROOT))
TS = datetime.now(timezone.utc).replace(microsecond=0).isoformat()

cbl = CBL.read_text().splitlines()

def ln(pattern, start=0):
    rx = re.compile(pattern)
    for i, line in enumerate(cbl[start:], start + 1):
        if rx.search(line):
            return i
    raise SystemExit(f"pattern not found: {pattern}")

paragraphs = [(i, m.group(1)) for i, l in enumerate(cbl, 1)
              if (m := re.match(r"^ {7}([A-Z0-9-]+)\.\s*$", l)) and m.group(1) not in
              ("WORKING-STORAGE", "LINKAGE")]
copybooks = [(i, m.group(1)) for i, l in enumerate(cbl, 1) if (m := re.search(r"COPY\s+([A-Z0-9]+)\.", l))]
def exec_stmt(start):
    end = next(j for j in range(start - 1, len(cbl)) if "END-EXEC" in cbl[j])
    text = " ".join(l[7:72].strip() for l in cbl[start - 1:end + 1] if l[6:7] != "*")
    return re.sub(r"\s+", " ", text.split("END-EXEC")[0]).strip()

cics = [(i, exec_stmt(i)) for i, l in enumerate(cbl, 1) if "EXEC CICS" in l]

# BMS fields (named only) with length / pos / attributes
bms_fields, cur = [], None
for i, l in enumerate(BMS.read_text().splitlines(), 1):
    m = re.match(r"^([A-Z0-9]+)\s+DFHMDF\s+(.*)", l)
    if re.match(r"^\s*DFHMDF|^[A-Z0-9]+\s+DFHMDF", l):
        cur = {"name": m.group(1) if m else None, "line": i, "attrb": None, "length": None, "pos": None, "initial": None}
        bms_fields.append(cur)
    if cur is None:
        continue
    if (a := re.search(r"ATTRB=\(([^)]*)\)", l)): cur["attrb"] = a.group(1).split(",")
    if (a := re.search(r"LENGTH=(\d+)", l)): cur["length"] = int(a.group(1))
    if (a := re.search(r"POS=\((\d+),(\d+)\)", l)): cur["pos"] = [int(a.group(1)), int(a.group(2))]
    if (a := re.search(r"INITIAL='(.*?)'?\s*-?$", l)) and cur["initial"] is None: cur["initial"] = a.group(1).rstrip("'")
named = [f for f in bms_fields if f["name"]]
for f in named:
    f["role"] = "input" if "UNPROT" in (f["attrb"] or []) else "output"

def csd_block(kind, name):
    text = CSD.read_text().splitlines()
    for i, l in enumerate(text, 1):
        if l.startswith(f" DEFINE {kind}({name})"):
            block = [l]
            for nxt in text[i:]:
                if nxt.startswith(" DEFINE"):
                    break
                block.append(nxt)
            return {"line": i, "text": " ".join(s.strip() for s in block)}
    return None

seed = [l for l in JCL.read_text().splitlines() if re.match(r"^(ADMIN|USER)\d{3,4}", l)]

analysis = {
    "workbench": "cics-modernization",
    "phase": "discovery",
    "agent": "legacy-agent",
    "generated_at": TS,
    "scope": {"transaction": "CU00", "program": "COUSR00C", "mapset": "COUSR00", "map": "COUSR0A"},
    "sources": [SRC(p) for p in (CBL, BMS, APP / "cpy-bms" / "COUSR00.CPY", CSD, JCL)] +
               [f"app/cpy/{c}.cpy" for _, c in copybooks if (APP / "cpy" / f"{c}.cpy").exists()],
    "inventory_counts": {"transactions": 1, "programs": 1, "copybooks": len(copybooks), "bmsMaps": 1,
                         "vsamFiles": 1, "db2Tables": 0, "mqQueues": 0, "jclJobs": 1},
    "transactions": [{"tranid": "CU00", "program": "COUSR00C", "csd": {"source": SRC(CSD), **csd_block("TRANSACTION", "CU00")}}],
    "programs": [{
        "name": "COUSR00C", "source": SRC(CBL), "language": "COBOL", "type": "CICS online, pseudo-conversational",
        "function": cbl[4].split(":", 1)[1].strip(),
        "csd": {"source": SRC(CSD), **csd_block("PROGRAM", "COUSR00C")},
        "loc": len(cbl),
        "paragraphs": [{"name": n, "line": i} for i, n in paragraphs],
        "copybooks": [{"name": c, "line": i, "kind": "IBM-supplied" if c.startswith("DFH") else "application"} for i, c in copybooks],
        "cics_commands": [{"line": i, "text": t} for i, t in cics],
        "complexity": "Medium",
    }],
    "program_dependencies": [
        {"from": "COUSR00C", "to": "COSGN00C", "type": "XCTL", "condition": "EIBCALEN = 0", "line": ln(r"MOVE 'COSGN00C' TO CDEMO-TO-PROGRAM")},
        {"from": "COUSR00C", "to": "COADM01C", "type": "XCTL", "condition": "EIBAID = DFHPF3", "line": ln(r"MOVE 'COADM01C' TO CDEMO-TO-PROGRAM")},
        {"from": "COUSR00C", "to": "COUSR02C", "type": "XCTL", "condition": "selection U/u", "line": ln(r"MOVE 'COUSR02C'")},
        {"from": "COUSR00C", "to": "COUSR03C", "type": "XCTL", "condition": "selection D/d", "line": ln(r"MOVE 'COUSR03C'")},
        {"from": "COUSR00C", "to": "CU00", "type": "RETURN TRANSID", "condition": "end of every task", "line": ln(r"TRANSID \(WS-TRANID\)")},
        {"from": "COADM01C", "to": "COUSR00C", "type": "XCTL", "condition": "admin menu option 1", "source": "app/cpy/COADM02Y.cpy:29"},
    ],
    "commarea": {
        "copybook": "app/cpy/COCOM01Y.cpy",
        "extension": {"name": "CDEMO-CU00-INFO", "line": ln(r"CDEMO-CU00-INFO"),
                      "fields": [{"name": "CDEMO-CU00-USRID-FIRST", "pic": "X(08)"}, {"name": "CDEMO-CU00-USRID-LAST", "pic": "X(08)"},
                                 {"name": "CDEMO-CU00-PAGE-NUM", "pic": "9(08)"}, {"name": "CDEMO-CU00-NEXT-PAGE-FLG", "pic": "X(01)", "values": {"Y": "NEXT-PAGE-YES", "N": "NEXT-PAGE-NO"}},
                                 {"name": "CDEMO-CU00-USR-SEL-FLG", "pic": "X(01)"}, {"name": "CDEMO-CU00-USR-SELECTED", "pic": "X(08)"}]},
        "fields_used": ["CDEMO-FROM-TRANID", "CDEMO-FROM-PROGRAM", "CDEMO-TO-PROGRAM", "CDEMO-PGM-CONTEXT"],
        "length_bytes": {"CARDDEMO-COMMAREA": 160, "CDEMO-CU00-INFO": 34, "total": 194},
    },
    "screens": [{"mapset": "COUSR00", "map": "COUSR0A", "source": SRC(BMS), "size": [24, 80],
                 "symbolic_map": "app/cpy-bms/COUSR00.CPY", "fields": named,
                 "pf_keys": {"ENTER": "Continue (search / select)", "PF3": "Back to COADM01C", "PF7": "Backward", "PF8": "Forward", "OTHER": "Invalid key message"}}],
    "data_stores": [{
        "ddname": "USRSEC", "dsname": "AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS", "type": "KSDS",
        "key": {"offset": 0, "length": 8, "field": "SEC-USR-ID"}, "record_size": [80, 80],
        "record_layout": "app/cpy/CSUSR01Y.cpy",
        "csd": {"source": SRC(CSD), **csd_block("FILE", "USRSEC")},
        "define_source": SRC(JCL),
        "access_by_cu00": ["STARTBR", "READNEXT", "READPREV", "ENDBR"],
        "seed_records": len(seed),
    }],
    "security": {"racf_profiles_in_repo": [], "csd_transaction_security": "RESSEC(NO) CMDSEC(NO)",
                 "in_program_role_check": False,
                 "access_path": "CA00 admin menu (COADM01C) reached only when COSGN00C sees CDEMO-USRTYP-ADMIN"},
    "external_interfaces": [{"system": "VSAM", "method": "CICS file control (browse)", "resource": "USRSEC"}],
}
out = Path(__file__).parent / "output" / "analysis.json"
out.write_text(json.dumps(analysis, indent=2) + "\n")
print(out, len(named), "named BMS fields", len(paragraphs), "paragraphs", len(copybooks), "copybooks")

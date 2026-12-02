"""Stage 3 (02-transaction-grouping) artifact generator, scoped to CU00 and its coupled transactions."""
import json, os
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../transaction_grouping"))
os.makedirs(OUT, exist_ok=True)
def w(n, o):
    with open(os.path.join(OUT, n), "w") as f: json.dump(o, f, indent=2); f.write("\n")

T = {
 "CU00": {"program": "COUSR00C", "map": "COUSR00/COUSR0A", "purpose": "List/browse users", "crud": "Inquiry (R-browse)", "in_scope": True},
 "CU01": {"program": "COUSR01C", "map": "COUSR01/COUSR1A", "purpose": "Add user", "crud": "Create", "in_scope": False},
 "CU02": {"program": "COUSR02C", "map": "COUSR02/COUSR2A", "purpose": "Update user", "crud": "Update", "in_scope": False},
 "CU03": {"program": "COUSR03C", "map": "COUSR03/COUSR3A", "purpose": "Delete user", "crud": "Delete", "in_scope": False},
 "CA00": {"program": "COADM01C", "map": "COADM01/COADM1A", "purpose": "Admin menu", "crud": "Navigation", "in_scope": False},
 "CC00": {"program": "COSGN00C", "map": "COSGN00/COSGN0A", "purpose": "Sign-on", "crud": "Read (auth)", "in_scope": False},
}
w("transaction_groups.json", {"focus": "CU00", "groups": [
  {"id": "TG-USRADM", "name": "User Security Administration", "domain": "DOM-SEC-ADMIN", "transactions": ["CU00", "CU01", "CU02", "CU03"],
   "anchor": "CU00", "rationale": ["CU00 is the hub: XCTL to CU02/CU03 with CDEMO-CU00-USR-SELECTED, they return via PF3", "All four own USRSEC CRUD", "Same admin-only audience from CA00 options 1-4", "Shared COMMAREA layout pattern CDEMO-CUnn-INFO"],
   "members": {k: T[k] for k in ["CU00", "CU01", "CU02", "CU03"]}},
  {"id": "TG-ACCESS", "name": "Sign-on & Admin Navigation", "domain": "DOM-SECURITY", "transactions": ["CC00", "CA00"],
   "rationale": ["Entry path to CU00", "CC00 reads USRSEC for authentication", "CA00 dispatches to CU00..CU03"], "members": {k: T[k] for k in ["CC00", "CA00"]}}]})

w("business_domains.json", {"domains": [
  {"id": "DOM-SEC-ADMIN", "name": "Administration - User Security Management", "capability": "Maintain application users and roles (A/U)", "transactions": ["CU00", "CU01", "CU02", "CU03"], "entity_owner": "UserSecurity", "target_module": "React `admin/users` module + Spring `useradmin` service"},
  {"id": "DOM-SECURITY", "name": "Security - Authentication & Menus", "capability": "Sign-on, role-based menu routing", "transactions": ["CC00", "CA00", "CM00"], "entity_owner": "UserSecurity (read)", "target_module": "Auth/JWT + menu module"}]})

w("transaction_dependency_map.json", {"edges": [
  {"from": "CA00", "to": "CU00", "type": "XCTL", "evidence": "app/cpy/COADM02Y.cpy:29, app/cbl/COADM01C.cbl:146"},
  {"from": "CU00", "to": "CA00", "type": "XCTL", "trigger": "PF3", "evidence": "app/cbl/COUSR00C.cbl:125-127"},
  {"from": "CU00", "to": "CU02", "type": "XCTL", "trigger": "U", "data": "CDEMO-CU00-USR-SELECTED", "evidence": "app/cbl/COUSR00C.cbl:190-198"},
  {"from": "CU00", "to": "CU03", "type": "XCTL", "trigger": "D", "data": "CDEMO-CU00-USR-SELECTED", "evidence": "app/cbl/COUSR00C.cbl:200-208"},
  {"from": "CU02", "to": "CU00", "type": "XCTL", "trigger": "PF3 -> CDEMO-FROM-PROGRAM", "evidence": "app/cbl/COUSR02C.cbl:113-117"},
  {"from": "CU03", "to": "CU00", "type": "XCTL", "trigger": "PF3 -> CDEMO-FROM-PROGRAM", "evidence": "app/cbl/COUSR03C.cbl:112-116"},
  {"from": "CU00", "to": "CC00", "type": "XCTL", "trigger": "EIBCALEN=0", "evidence": "app/cbl/COUSR00C.cbl:110-112"},
  {"from": "CC00", "to": "CA00", "type": "XCTL", "trigger": "admin user type", "evidence": "app/cbl/COSGN00C.cbl:232"}],
  "coupling": {"CU00-CU02": "tight (selected key in COMMAREA, round trip)", "CU00-CU03": "tight (same)", "CU00-CU01": "loose (shared entity/menu only)", "CU00-CA00": "medium (menu entry/exit)"},
  "shared_programs": [], "link_call": []})

w("workflow_groups.json", {"workflows": [
  {"id": "WF-01", "name": "Find and update a user", "path": ["CC00", "CA00", "CU00", "CU02", "CU00"], "journeys": ["UJ-02", "UJ-04"]},
  {"id": "WF-02", "name": "Find and delete a user", "path": ["CC00", "CA00", "CU00", "CU03", "CU00"], "journeys": ["UJ-02", "UJ-05"]},
  {"id": "WF-03", "name": "Browse users", "path": ["CA00", "CU00", "CU00(PF7/PF8)", "CA00"], "journeys": ["UJ-01", "UJ-03", "UJ-06"]},
  {"id": "WF-04", "name": "Add a user", "path": ["CA00", "CU01", "CA00"], "note": "not reachable from CU00"}]})

w("entity_transaction_matrix.json", {"entities": ["UserSecurity (USRSEC)", "CARDDEMO-COMMAREA"], "matrix": {
  "CU00": {"UserSecurity (USRSEC)": "R (STARTBR/READNEXT/READPREV/ENDBR)", "CARDDEMO-COMMAREA": "R/W (CDEMO-CU00-INFO)"},
  "CU01": {"UserSecurity (USRSEC)": "C (WRITE)", "CARDDEMO-COMMAREA": "R/W"},
  "CU02": {"UserSecurity (USRSEC)": "R/U (READ UPDATE, REWRITE)", "CARDDEMO-COMMAREA": "R (CDEMO-CU02-USR-SELECTED)"},
  "CU03": {"UserSecurity (USRSEC)": "R/D (READ UPDATE, DELETE)", "CARDDEMO-COMMAREA": "R (CDEMO-CU03-USR-SELECTED)"},
  "CC00": {"UserSecurity (USRSEC)": "R (READ)", "CARDDEMO-COMMAREA": "W"},
  "CA00": {"UserSecurity (USRSEC)": "- (declared only)", "CARDDEMO-COMMAREA": "R/W"}},
  "master_detail": "CU00 (list/master) -> CU02/CU03 (detail actions) on key SEC-USR-ID"})

w("modernization_boundaries.json", {"candidates": [
  {"id": "MB-01", "name": "User Admin module", "transactions": ["CU00", "CU01", "CU02", "CU03"], "deployable_unit": "useradmin API + admin/users UI",
   "joint_migration_required": ["CU00", "CU02", "CU03"], "reason": "CU00 row actions hand off the selected key to CU02/CU03 and they return to CU00"},
  {"id": "MB-00", "name": "Auth & menus (prerequisite)", "transactions": ["CC00", "CA00"], "deployable_unit": "auth/menu", "reason": "CU00 requires an authenticated admin session (COMMAREA -> JWT)"}],
  "this_workbench_scope": {"in_scope": ["CU00 (COUSR00C, COUSR00.bms)"], "interfaces_to_stub_or_reuse": ["CA00 entry/PF3 target", "CU02/CU03 action targets", "CC00 session"]}})

w("migration_waves.json", {"waves": [
  {"wave": 0, "name": "Foundation", "items": ["MB-00 Auth & menus (CC00, CA00)", "user_security table"], "status_in_repo": "done (MIGRATION-PLAN E2)"},
  {"wave": 1, "name": "User admin list (this workbench)", "items": ["CU00 List Users"], "complexity": "Low-Medium", "depends_on": [0]},
  {"wave": 2, "name": "User admin actions", "items": ["CU02 Update", "CU03 Delete", "CU01 Add"], "complexity": "Low", "depends_on": [1], "note": "CU02/CU03 depend on CU00 hand-off contract"}],
  "recommended_order": ["CC00/CA00", "CU00", "CU02", "CU03", "CU01"]})
print("grouping artifacts written to", OUT)

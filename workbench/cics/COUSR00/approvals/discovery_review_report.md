# Discovery Review Gate — Checkpoint 1 (CU00 / COUSR00C / COUSR00)

Generated: 2026-12-02T12:19:00+05:30 · Orchestrator: agentic-workbench-orchestrator-cics
Stages under review: 02-environment-setup-skill-cics (completed), 02-legacy-discovery-agent, 02-transaction-grouping

## Artifacts

| Stage | Artifact |
|---|---|
| Environment | environment/setup_report.md |
| Discovery | discovery/discovery_report.md, screen_inventory.json, transaction_catalog.json, business_rules.json, entity_model.json, navigation_flow.json, dependency_graph.json, integration_inventory.json, modernization_metadata.json |
| Grouping | transaction_grouping/domain_catalog.md, transaction_groups.json, business_domains.json, transaction_dependency_map.json, workflow_groups.json, entity_transaction_matrix.json, modernization_boundaries.json, migration_waves.json |

## Reviewer checklist

| Check | Result | Evidence |
|---|---|---|
| Application inventory | Complete | 1 transaction, 1 program, 1 mapset/map, 1 VSAM file, 8 copybooks |
| Program inventory | Complete | 16 paragraphs, call graph in dependency_graph.json |
| Transaction inventory | Complete | CU00 + 5 related (CU01-03, CA00, CC00) verified in app/csd/CARDDEMO.CSD |
| Program dependencies | Complete | XCTL to COADM01C/COUSR02C/COUSR03C/COSGN00C; no LINK/CALL |
| Screen flows | Complete | 89 BMS fields parsed; all 59 named fields referenced in COBOL and present in symbolic map (automated cross-check) |
| Data flows | Complete | USRSEC browse (STARTBR/READNEXT/READPREV/ENDBR); layout CSUSR01Y = 80 bytes matches IDCAMS RECORDSIZE(80,80), KEYS(8,0) |
| CICS resources | Complete | TRANSACTION CU00, PROGRAM COUSR00C, MAPSET COUSR00, FILE USRSEC |
| Business rules | 29 rules + 9 quirks, each with source line range | business_rules.json |
| Batch / integrations | DUSRSECJ, CLOSEFIL/OPENFIL, ESDSRRDS; no DB2/MQ/IMS/external | integration_inventory.json |

## Findings for the reviewer's decision

1. **Existing target already in repo** — CU00 was ported earlier (PR #59; carddemo-online-api useradmin, UserListPage.tsx, docs/online/CU00.md). Recommendation: downstream stages validate/extend this port instead of generating a parallel one.
2. **Q-CU00-07 security** — COUSR00C has no admin check of its own; target must enforce the admin role server-side.
3. **Q-CU00-01 / Q-CU00-05** — misleading PF8 message and EBCDIC collation: decide in Requirements whether to reproduce or record as a deviation (existing port records the collation deviation).
4. Environment deviations: PostgreSQL 15 on port 5433 (5432 kept for the repo's docker-compose); git global identity not changed; Node 22 alongside Node 24.

## Decision

Reply with **APPROVED_DISCOVERY** or **REJECTED_DISCOVERY** (with reasons). Requirements (02-requirement-specification-agent) will not start until approval.

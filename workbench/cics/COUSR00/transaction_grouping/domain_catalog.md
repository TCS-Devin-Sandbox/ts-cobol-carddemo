# Stage 3 — Domain Catalog (02-transaction-grouping)

Focus transaction: **CU00 (COUSR00C / COUSR00)**. Related transactions were analysed only to set boundaries.

## Domains

| Domain | Transactions | Capability | Target module |
|---|---|---|---|
| DOM-SEC-ADMIN Administration – User Security | CU00, CU01, CU02, CU03 | Maintain users and roles | React `admin/users` + Spring `useradmin` |
| DOM-SECURITY Authentication & Menus | CC00, CA00, CM00 | Sign-on, role-based routing | Auth/JWT + menus |

## CRUD classification (UserSecurity / USRSEC)

| Tran | Program | CRUD | Coupling to CU00 |
|---|---|---|---|
| **CU00** | COUSR00C | Inquiry (browse) | — |
| CU01 | COUSR01C | Create | loose (shared entity, menu) |
| CU02 | COUSR02C | Update | tight (selected key via COMMAREA, PF3 returns) |
| CU03 | COUSR03C | Delete | tight (same) |
| CC00 | COSGN00C | Read (auth) | prerequisite session |
| CA00 | COADM01C | Navigation | entry (option 1) / PF3 target |

## Workflows

- WF-01 Find & update: CC00 → CA00 → CU00 → CU02 → CU00
- WF-02 Find & delete: CC00 → CA00 → CU00 → CU03 → CU00
- WF-03 Browse: CA00 → CU00 (PF7/PF8) → CA00
- WF-04 Add: CA00 → CU01 → CA00 (not reachable from CU00)

## Modernization boundaries & waves

- **MB-01 User Admin module** (CU00–CU03); CU00, CU02 and CU03 must migrate together or share the hand-off contract (selected user id).
- **MB-00 Auth & menus** prerequisite (already ported in repo, MIGRATION-PLAN E2).
- Waves: 0 Foundation (done) → **1 CU00 (this workbench)** → 2 CU02, CU03, CU01.
- In this workbench CA00, CU02, CU03 and CC00 are interface dependencies to reuse from the existing port, not to regenerate.

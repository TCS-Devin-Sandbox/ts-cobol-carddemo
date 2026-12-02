# React Application Design — CU00

- **Route:** `/admin/users` → `<RequireAdmin><UserListPage/></RequireAdmin>` (App.tsx:55). Menu route mapping `COUSR00C → /admin/users` (MenuController.java:98).
- **Page:** `src/pages/UserListPage.tsx`
  - State: `startInput`, `startId`, `page: UserPage`, `number`, `selections`, `busy`, `error`, `info`.
  - `enter()` (PROCESS-ENTER-KEY): first non-blank selection in row order; U/D → navigate with selected id; other → refresh page 1 and show "Invalid selection. Valid values are U and D" (FR-CU00-009); no selection → `load(startInput, 1)`.
  - `turn(forward)` (PF7/PF8): uses `lastKey`/`firstKey` cursors; boundary messages FR-CU00-006/007.
  - `back()` (PF3) → `/admin`.
- **API client:** `src/api/userAdmin.ts` `list(startId, {after|before})`.
- **Shared components:** `ScreenHeader` (Tran/Prog/date/time/page), `MessageLine` (info + error/alert), `FunctionKeyBar`, `useFunctionKeys` (invalid key → "Invalid key pressed. Please see below...").
- **Changes made in this stage:** invalid selection now refreshes the list (Q-CU00-09 reproduced as approved); instruction line now reads "Type 'U' to Update or 'D' to Delete a User from the list" (BMS literal, SR-CU00-001).

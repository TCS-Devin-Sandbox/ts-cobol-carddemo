# Remediation Recommendations — CU00

| Defect | Recommendation | Effort |
|---|---|---|
| VD-03 | Load 100k synthetic users; run k6/JMeter at 50 concurrent users against GET /api/admin/users; confirm p95 < 300 ms | S |
| VD-04 | Add vitest assertion that Search User ID regains focus after each response; add axe-core scan to UserAdminPages tests | XS |
| VD-02 | Optionally rename headings to 'Sel' / 'Type' to mirror BMS, or record as accepted UI deviation | XS |
| VD-05 | Add UI test: list API 500 → message 'Unable to lookup User...' | XS |
| — | Run a recorded live-browser E2E of WF-01/WF-03 before release | S |

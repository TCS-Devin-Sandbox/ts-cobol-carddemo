# Rollback plan — USRSEC
- Before cutover: take a manual RDS snapshot and keep the USRSEC KSDS + REPRO flat file unchanged (CICS read-only window).
- Rollback = point CC00/CU00–CU03 back to CICS; `DROP SCHEMA carddemo_useradmin CASCADE` (or restore snapshot).
- Users added/changed in the target after cutover are exported from `user_security` (IDs/names/type) and re-keyed on the host; passwords must be reset because the target stores only hashes.

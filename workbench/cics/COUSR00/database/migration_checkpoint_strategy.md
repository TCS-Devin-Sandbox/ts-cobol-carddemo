# Migration Checkpoint Strategy — USRSEC

1. Unload USRSEC KSDS in key order (IDCAMS REPRO) → convert EBCDIC → UTF-8 by copybook CSUSR01Y.
2. Load in key order; after each commit batch update `migration_status.last_key` and `rows_loaded`.
3. Restart: rows with `user_id <= last_key` are skipped (`WHERE id > last_key` + `ON CONFLICT DO NOTHING`); verified by rerunning `migration_scripts.sql` (0 new rows).
4. Sync point: run while CICS file USRSEC is closed (CLOSEFIL) and reopen after (OPENFIL) to avoid online updates mid-load.
5. Reconcile: row count and per-key field comparison vs unload; passwords verified by bcrypt check, not by value.

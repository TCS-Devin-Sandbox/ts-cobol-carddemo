-- CU00 target schema (PostgreSQL 15). Column-compatible with carddemo-online-api V3__user_security.sql.
-- Source: VSAM KSDS AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS, copybook CSUSR01Y (LRECL 80, KEYS(8,0)).
CREATE SCHEMA IF NOT EXISTS carddemo;
SET search_path = carddemo;
CREATE TABLE IF NOT EXISTS user_security (
  user_id       CHAR(8)      COLLATE "C" PRIMARY KEY,                  -- SEC-USR-ID    X(08) key
  first_name    CHAR(20)     NOT NULL,                                 -- SEC-USR-FNAME X(20)
  last_name     CHAR(20)     NOT NULL,                                 -- SEC-USR-LNAME X(20)
  password_hash VARCHAR(100) NOT NULL,                                 -- SEC-USR-PWD   X(08) -> bcrypt hash (never plaintext)
  user_type     CHAR(1)      NOT NULL CHECK (user_type IN ('A','U')),  -- SEC-USR-TYPE  X(01)
  filler        CHAR(23)     NOT NULL DEFAULT ''                       -- SEC-USR-FILLER X(23)
);
COMMENT ON TABLE  user_security IS 'USRSEC KSDS (CSUSR01Y). CU00 = keyset browse on user_id';
COMMENT ON COLUMN user_security.password_hash IS 'SENSITIVE: bcrypt; never selected by CU00';
CREATE TABLE IF NOT EXISTS migration_status (
  load_id     TEXT PRIMARY KEY, source_dataset TEXT NOT NULL, target_table TEXT NOT NULL,
  last_key    CHAR(8), rows_loaded INT NOT NULL DEFAULT 0, status TEXT NOT NULL CHECK (status IN ('RUNNING','DONE','FAILED')),
  updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

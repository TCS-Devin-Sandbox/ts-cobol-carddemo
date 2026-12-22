-- Database agent target DDL for VSAM KSDS USRSEC (CSUSR01Y, KEYS(8,0), RECORDSIZE(80,80)).
CREATE SCHEMA IF NOT EXISTS carddemo_useradmin;
CREATE TABLE IF NOT EXISTS carddemo_useradmin.user_security (
    user_security_id BIGINT GENERATED ALWAYS AS IDENTITY,  -- surrogate (workbench gate)
    user_id       CHAR(8)      NOT NULL,                   -- SEC-USR-ID   X(08)  KSDS key
    first_name    VARCHAR(20)  NOT NULL,                   -- SEC-USR-FNAME X(20)
    last_name     VARCHAR(20)  NOT NULL,                   -- SEC-USR-LNAME X(20)
    password_hash VARCHAR(100) NOT NULL,                   -- SEC-USR-PWD  X(08) -> bcrypt
    user_type     CHAR(1)      NOT NULL,                   -- SEC-USR-TYPE X(01)
    filler        CHAR(23)     NOT NULL DEFAULT '',        -- SEC-USR-FILLER X(23)
    created_at    TIMESTAMP    NOT NULL DEFAULT now(),
    updated_at    TIMESTAMP    NOT NULL DEFAULT now()
);
ALTER TABLE carddemo_useradmin.user_security ADD CONSTRAINT pk_user_security PRIMARY KEY (user_security_id);
ALTER TABLE carddemo_useradmin.user_security ADD CONSTRAINT uq_user_security_user_id UNIQUE (user_id);
ALTER TABLE carddemo_useradmin.user_security ADD CONSTRAINT ck_user_security_type CHECK (user_type IN ('A','U'));
-- CU00 browse: STARTBR/READNEXT/READPREV over the key in a fixed byte collation.
CREATE INDEX IF NOT EXISTS ix_user_security_user_id_c ON carddemo_useradmin.user_security (user_id COLLATE "C");
-- KSDS: no RRDS sequence required. Identity column on user_security_id owns its implicit sequence.
-- CU00 list projection: never exposes password_hash (BR-CU00-16).
CREATE OR REPLACE VIEW carddemo_useradmin.v_user_list AS
SELECT rtrim(user_id) AS user_id, first_name, last_name, user_type
FROM carddemo_useradmin.user_security;
CREATE OR REPLACE FUNCTION carddemo_useradmin.touch_updated_at() RETURNS trigger AS $$
BEGIN NEW.updated_at := now(); RETURN NEW; END $$ LANGUAGE plpgsql;
DROP TRIGGER IF EXISTS trg_user_security_touch ON carddemo_useradmin.user_security;
CREATE TRIGGER trg_user_security_touch BEFORE UPDATE ON carddemo_useradmin.user_security
FOR EACH ROW EXECUTE FUNCTION carddemo_useradmin.touch_updated_at();

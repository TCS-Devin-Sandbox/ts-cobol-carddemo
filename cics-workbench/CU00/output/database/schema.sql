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

-- Generated for CU00 / COUSR00C (USRSEC KSDS -> PostgreSQL 16)
CREATE SCHEMA IF NOT EXISTS carddemo;

-- USRSEC KSDS (AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS), layout CSUSR01Y, KEYS(8,0), RECORDSIZE(80,80)
CREATE TABLE IF NOT EXISTS carddemo.user_security (
    user_id        VARCHAR(8)   COLLATE "C" NOT NULL,  -- SEC-USR-ID     PIC X(08)
    first_name     VARCHAR(20)  NOT NULL DEFAULT '',   -- SEC-USR-FNAME  PIC X(20)
    last_name      VARCHAR(20)  NOT NULL DEFAULT '',   -- SEC-USR-LNAME  PIC X(20)
    password_hash  VARCHAR(100) NOT NULL,              -- SEC-USR-PWD    PIC X(08), stored as bcrypt hash
    user_type      CHAR(1)      NOT NULL,              -- SEC-USR-TYPE   PIC X(01)
    filler         VARCHAR(23)  NOT NULL DEFAULT '',   -- SEC-USR-FILLER PIC X(23)
    created_at     TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

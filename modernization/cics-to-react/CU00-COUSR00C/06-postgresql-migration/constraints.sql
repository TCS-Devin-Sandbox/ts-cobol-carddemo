-- Generated for CU00 / COUSR00C (USRSEC KSDS -> PostgreSQL 16)
ALTER TABLE carddemo.user_security
    ADD CONSTRAINT pk_user_security PRIMARY KEY (user_id);
ALTER TABLE carddemo.user_security
    ADD CONSTRAINT ck_user_security_user_type CHECK (user_type IN ('A', 'U'));
ALTER TABLE carddemo.user_security
    ADD CONSTRAINT ck_user_security_user_id CHECK (user_id <> '' AND user_id = rtrim(user_id));

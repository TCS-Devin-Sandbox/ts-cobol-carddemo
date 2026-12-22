ALTER TABLE carddemo_useradmin.user_security ADD CONSTRAINT pk_user_security PRIMARY KEY (user_security_id);
ALTER TABLE carddemo_useradmin.user_security ADD CONSTRAINT uq_user_security_user_id UNIQUE (user_id);
ALTER TABLE carddemo_useradmin.user_security ADD CONSTRAINT ck_user_security_type CHECK (user_type IN ('A','U'));

-- CU00 browse: STARTBR/READNEXT/READPREV over the key in a fixed byte collation.
CREATE INDEX IF NOT EXISTS ix_user_security_user_id_c ON carddemo_useradmin.user_security (user_id COLLATE "C");

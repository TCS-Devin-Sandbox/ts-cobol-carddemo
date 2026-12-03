-- Generated for CU00 / COUSR00C (USRSEC KSDS -> PostgreSQL 16)
-- Primary key index (pk_user_security) serves the C-collation browse.
CREATE UNIQUE INDEX IF NOT EXISTS ux_user_security_ebcdic_key
    ON carddemo.user_security (carddemo.ebcdic_sort_key(user_id));

CREATE TRIGGER trg_user_security_updated_at
    BEFORE UPDATE ON carddemo.user_security
    FOR EACH ROW EXECUTE FUNCTION carddemo.touch_updated_at();

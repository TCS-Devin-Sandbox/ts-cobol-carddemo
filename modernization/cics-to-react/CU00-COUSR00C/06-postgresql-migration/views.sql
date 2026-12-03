-- Generated for CU00 / COUSR00C (USRSEC KSDS -> PostgreSQL 16)
-- Read model for GET /api/users (CU00): never exposes password_hash / filler.
CREATE OR REPLACE VIEW carddemo.v_user_list AS
SELECT user_id, first_name, last_name, user_type,
       carddemo.ebcdic_sort_key(user_id) AS browse_key
FROM carddemo.user_security;

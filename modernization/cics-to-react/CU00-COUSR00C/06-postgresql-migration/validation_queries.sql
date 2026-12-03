-- Generated for CU00 / COUSR00C (USRSEC KSDS -> PostgreSQL 16)
-- Post-load validation (see validation_plan.md)
SELECT 'row_count' AS check, count(*)::TEXT AS result FROM carddemo.user_security;
SELECT 'null_or_blank_keys', count(*)::TEXT FROM carddemo.user_security WHERE user_id IS NULL OR user_id = '';
SELECT 'blank_user_type', count(*)::TEXT FROM carddemo.user_security WHERE btrim(user_type) = '';
SELECT 'other_user_type', count(*)::TEXT FROM carddemo.user_security WHERE user_type NOT IN ('A','U');
SELECT 'duplicate_keys', count(*)::TEXT FROM (SELECT user_id FROM carddemo.user_security GROUP BY user_id HAVING count(*) > 1) d;
SELECT 'unhashed_passwords', count(*)::TEXT FROM carddemo.user_security WHERE password_hash NOT LIKE '$2%';
SELECT 'admin_count', count(*)::TEXT FROM carddemo.user_security WHERE user_type = 'A';

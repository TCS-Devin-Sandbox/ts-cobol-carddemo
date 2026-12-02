-- CU00 access paths (IR-CU00-001). :p = parameter. Page size 10, look-ahead 11.
-- ENTER / initial (STARTBR GTEQ + READNEXT):
SELECT user_id, first_name, last_name, user_type FROM carddemo.user_security WHERE user_id >= :startId ORDER BY user_id LIMIT 11;
-- PF8 forward (skip current last key):
SELECT user_id, first_name, last_name, user_type FROM carddemo.user_security WHERE user_id > :after ORDER BY user_id LIMIT 11;
-- PF7 backward (READPREV), reversed to ascending for display:
SELECT * FROM (SELECT user_id, first_name, last_name, user_type FROM carddemo.user_security WHERE user_id < :before ORDER BY user_id DESC LIMIT 11) p ORDER BY user_id;

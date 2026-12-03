-- Generated for CU00 / COUSR00C (USRSEC KSDS -> PostgreSQL 16)
-- CU00 browse queries (page size 10 + 1 lookahead row => hasNext).
-- ENTER / first entry: STARTBR GTEQ :start_id (blank = LOW-VALUES) + READNEXT x11
SELECT user_id, first_name, last_name, user_type FROM carddemo.v_user_list
 WHERE browse_key >= carddemo.ebcdic_sort_key(:'start_id')
 ORDER BY browse_key LIMIT 11;

-- PF8: start after CDEMO-CU00-USRID-LAST
SELECT user_id, first_name, last_name, user_type FROM carddemo.v_user_list
 WHERE browse_key > carddemo.ebcdic_sort_key(:'last_key')
 ORDER BY browse_key LIMIT 11;

-- PF7: READPREV x10 before CDEMO-CU00-USRID-FIRST, displayed ascending
SELECT * FROM (
  SELECT user_id, first_name, last_name, user_type, browse_key FROM carddemo.v_user_list
   WHERE browse_key < carddemo.ebcdic_sort_key(:'first_key')
   ORDER BY browse_key DESC LIMIT 10) p
 ORDER BY browse_key;

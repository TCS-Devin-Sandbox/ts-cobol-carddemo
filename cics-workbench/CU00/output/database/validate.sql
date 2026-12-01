SELECT count(*) AS target_count,
       md5(string_agg(rtrim(user_id)||'|'||first_name||'|'||last_name||'|'||user_type||E'\n', '' ORDER BY user_id COLLATE "C")) AS target_md5,
       count(*) FILTER (WHERE password_hash !~ '^\$2[aby]\$') AS unhashed_passwords,
       count(*) - count(DISTINCT user_id) AS duplicate_keys
FROM carddemo_useradmin.user_security;

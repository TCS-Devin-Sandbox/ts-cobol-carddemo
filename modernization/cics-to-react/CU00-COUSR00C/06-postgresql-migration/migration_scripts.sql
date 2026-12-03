-- Generated for CU00 / COUSR00C (USRSEC KSDS -> PostgreSQL 16)
-- Load USRSEC unload (80-byte FB records, already converted EBCDIC -> UTF-8) into user_security.
-- CSV with control-char delimiter/quote: no backslash escaping, each line is loaded verbatim.
-- Usage: psql -v ON_ERROR_STOP=1 -v usrsec_file=/path/USRSEC.PS.txt -f migration_scripts.sql
BEGIN;
CREATE TEMP TABLE stg_usrsec (rec TEXT) ON COMMIT DROP;
\set copy_cmd '\\copy stg_usrsec (rec) FROM ' :'usrsec_file' ' WITH (FORMAT csv, DELIMITER E''\\x1f'', QUOTE E''\\x1e'')'
:copy_cmd

INSERT INTO carddemo.user_security (user_id, first_name, last_name, password_hash, user_type, filler)
SELECT rtrim(substr(r, 1, 8)),
       rtrim(substr(r, 9, 20)),
       rtrim(substr(r, 29, 20)),
       crypt(upper(rtrim(substr(r, 49, 8))), gen_salt('bf')),
       substr(r, 57, 1),
       rtrim(substr(r, 58, 23))
FROM (SELECT rpad(rec, 80) AS r FROM stg_usrsec WHERE rtrim(rec) <> '') s
ON CONFLICT (user_id) DO NOTHING;

SELECT (SELECT count(*) FROM stg_usrsec WHERE rtrim(rec) <> '') AS source_records,
       (SELECT count(*) FROM carddemo.user_security)            AS target_rows;
COMMIT;

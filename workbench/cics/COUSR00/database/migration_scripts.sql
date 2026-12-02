-- Restartable load of the DUSRSECJ seed (synthetic) into user_security. Passwords hashed with bcrypt (pgcrypto).
CREATE EXTENSION IF NOT EXISTS pgcrypto;
SET search_path = carddemo, public;
INSERT INTO migration_status(load_id, source_dataset, target_table, status)
VALUES ('USRSEC-SEED', 'AWS.M2.CARDDEMO.USRSEC.PS', 'user_security', 'RUNNING')
ON CONFLICT (load_id) DO UPDATE SET status = 'RUNNING', updated_at = now();
INSERT INTO user_security(user_id, first_name, last_name, password_hash, user_type, filler)
SELECT id, fn, ln, crypt(pw, gen_salt('bf')), ty, ''
FROM (VALUES
 ('ADMIN001','MARGARET','GOLD','PASSWORD','A'), ('ADMIN002','RUSSELL','RUSSELL','PASSWORD','A'),
 ('ADMIN003','RAYMOND','WHITMORE','PASSWORD','A'), ('ADMIN004','EMMANUEL','CASGRAIN','PASSWORD','A'),
 ('ADMIN005','GRANVILLE','LACHAPELLE','PASSWORD','A'), ('USER0001','LAWRENCE','THOMAS','PASSWORD','U'),
 ('USER0002','AJITH','KUMAR','PASSWORD','U'), ('USER0003','LAURITZ','ALME','PASSWORD','U'),
 ('USER0004','AVERARDO','MAZZI','PASSWORD','U'), ('USER0005','LEE','TING','PASSWORD','U')) s(id, fn, ln, pw, ty)
WHERE id > COALESCE((SELECT last_key FROM migration_status WHERE load_id = 'USRSEC-SEED'), '')
ORDER BY id
ON CONFLICT (user_id) DO NOTHING;
UPDATE migration_status SET status = 'DONE', rows_loaded = (SELECT count(*) FROM user_security),
       last_key = (SELECT max(user_id) FROM user_security), updated_at = now() WHERE load_id = 'USRSEC-SEED';

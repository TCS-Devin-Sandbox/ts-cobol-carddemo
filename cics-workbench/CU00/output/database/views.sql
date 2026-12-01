-- CU00 list projection: never exposes password_hash (BR-CU00-16).
CREATE OR REPLACE VIEW carddemo_useradmin.v_user_list AS
SELECT rtrim(user_id) AS user_id, first_name, last_name, user_type
FROM carddemo_useradmin.user_security;
CREATE OR REPLACE FUNCTION carddemo_useradmin.touch_updated_at() RETURNS trigger AS $$
BEGIN NEW.updated_at := now(); RETURN NEW; END $$ LANGUAGE plpgsql;
DROP TRIGGER IF EXISTS trg_user_security_touch ON carddemo_useradmin.user_security;
CREATE TRIGGER trg_user_security_touch BEFORE UPDATE ON carddemo_useradmin.user_security
FOR EACH ROW EXECUTE FUNCTION carddemo_useradmin.touch_updated_at();

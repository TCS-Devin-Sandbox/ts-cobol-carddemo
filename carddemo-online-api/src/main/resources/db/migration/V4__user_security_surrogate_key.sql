-- Workbench CU00 audit D01/D02: surrogate identity key, USRSEC key kept as unique business key, audit columns.
ALTER TABLE user_security DROP CONSTRAINT user_security_pkey;
ALTER TABLE user_security ADD COLUMN user_security_id BIGINT GENERATED ALWAYS AS IDENTITY;
ALTER TABLE user_security ADD CONSTRAINT user_security_pkey PRIMARY KEY (user_security_id);
ALTER TABLE user_security ADD CONSTRAINT uq_user_security_user_id UNIQUE (user_id);
ALTER TABLE user_security ADD COLUMN created_at TIMESTAMPTZ NOT NULL DEFAULT now();
ALTER TABLE user_security ADD COLUMN updated_at TIMESTAMPTZ NOT NULL DEFAULT now();

CREATE FUNCTION user_security_touch_updated_at() RETURNS trigger AS $$
BEGIN
    NEW.updated_at := now();
    RETURN NEW;
END
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_user_security_touch BEFORE UPDATE ON user_security
    FOR EACH ROW EXECUTE FUNCTION user_security_touch_updated_at();

-- Generated for CU00 / COUSR00C (USRSEC KSDS -> PostgreSQL 16)
-- Sort key reproducing host EBCDIC (CP037) key order for the KSDS browse.
-- Order string: printable ASCII sorted by CP037 code point.
CREATE OR REPLACE FUNCTION carddemo.ebcdic_sort_key(v TEXT)
RETURNS BYTEA LANGUAGE plpgsql IMMUTABLE STRICT PARALLEL SAFE AS $$
DECLARE
    ord CONSTANT TEXT := ' .<(+|&!$*);-/,%_>?`:#@''="abcdefghijklmnopqr~stuvwxyz^[]{ABCDEFGHI}JKLMNOPQR\STUVWXYZ0123456789';
    out BYTEA := ''::BYTEA;
    p   INT;
BEGIN
    FOR i IN 1 .. length(v) LOOP
        p := strpos(ord, substr(v, i, 1));
        IF p = 0 THEN p := 255; END IF;
        out := out || set_byte('\x00'::BYTEA, 0, p);
    END LOOP;
    RETURN out;
END $$;

CREATE OR REPLACE FUNCTION carddemo.touch_updated_at()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
BEGIN NEW.updated_at := CURRENT_TIMESTAMP; RETURN NEW; END $$;

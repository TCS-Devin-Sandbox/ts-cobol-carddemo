-- Generated for CU00 / COUSR00C (USRSEC KSDS -> PostgreSQL 16)
-- Sort key reproducing host EBCDIC (CP037) key order for the KSDS browse.
-- cp037 holds the character for every EBCDIC byte X'01'..X'FF': the key byte is the
-- character's position, i.e. its real CP037 code point (bijective over Latin-1, so no collisions).
CREATE OR REPLACE FUNCTION carddemo.ebcdic_sort_key(v TEXT)
RETURNS BYTEA LANGUAGE plpgsql IMMUTABLE STRICT PARALLEL SAFE AS $$
DECLARE
    cp037 CONSTANT TEXT :=
        E'\u0001\u0002\u0003\u009c\u0009\u0086\u007f\u0097\u008d\u008e\u000b' ||
        E'\u000c\u000d\u000e\u000f\u0010\u0011\u0012\u0013\u009d\u0085\u0008' ||
        E'\u0087\u0018\u0019\u0092\u008f\u001c\u001d\u001e\u001f\u0080\u0081' ||
        E'\u0082\u0083\u0084\u000a\u0017\u001b\u0088\u0089\u008a\u008b\u008c' ||
        E'\u0005\u0006\u0007\u0090\u0091\u0016\u0093\u0094\u0095\u0096\u0004' ||
        E'\u0098\u0099\u009a\u009b\u0014\u0015\u009e\u001a \u00a0\u00e2' ||
        E'\u00e4\u00e0\u00e1\u00e3\u00e5\u00e7\u00f1\u00a2.<(+|&\u00e9\u00ea' ||
        E'\u00eb\u00e8\u00ed\u00ee\u00ef\u00ec\u00df!$*);\u00ac-/\u00c2' ||
        E'\u00c4\u00c0\u00c1\u00c3\u00c5\u00c7\u00d1\u00a6,%_>?\u00f8\u00c9' ||
        E'\u00ca\u00cb\u00c8\u00cd\u00ce\u00cf\u00cc`:#@''="\u00d8abcdefghi' ||
        E'\u00ab\u00bb\u00f0\u00fd\u00fe\u00b1\u00b0jklmnopqr\u00aa\u00ba' ||
        E'\u00e6\u00b8\u00c6\u00a4\u00b5~stuvwxyz\u00a1\u00bf\u00d0\u00dd' ||
        E'\u00de\u00ae^\u00a3\u00a5\u00b7\u00a9\u00a7\u00b6\u00bc\u00bd' ||
        E'\u00be[]\u00af\u00a8\u00b4\u00d7{ABCDEFGHI\u00ad\u00f4\u00f6\u00f2' ||
        E'\u00f3\u00f5}JKLMNOPQR\u00b9\u00fb\u00fc\u00f9\u00fa\u00ff\\\u00f7' ||
        E'STUVWXYZ\u00b2\u00d4\u00d6\u00d2\u00d3\u00d50123456789\u00b3\u00db' ||
        E'\u00dc\u00d9\u00da\u009f';
    out BYTEA := ''::BYTEA;
    p   INT;
BEGIN
    FOR i IN 1 .. length(v) LOOP
        p := strpos(cp037, substr(v, i, 1));
        IF p = 0 THEN
            RAISE EXCEPTION 'character % (U+%) has no CP037 code point', substr(v, i, 1),
                upper(to_hex(ascii(substr(v, i, 1))));
        END IF;
        out := out || set_byte('\x00'::BYTEA, 0, p);
    END LOOP;
    RETURN out;
END $$;

CREATE OR REPLACE FUNCTION carddemo.touch_updated_at()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
BEGIN NEW.updated_at := CURRENT_TIMESTAMP; RETURN NEW; END $$;

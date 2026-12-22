# Data mapping — USRSEC (CSUSR01Y) → carddemo_useradmin.user_security

| COBOL field | Offset | PIC | PostgreSQL column | Type | Transform |
|---|---|---|---|---|---|
| SEC-USR-ID | 0 | X(08) | user_id | CHAR(8) UNIQUE | EBCDIC→UTF-8; key; trailing spaces kept in CHAR, trimmed on read |
| SEC-USR-FNAME | 8 | X(20) | first_name | VARCHAR(20) | rtrim |
| SEC-USR-LNAME | 28 | X(20) | last_name | VARCHAR(20) | rtrim |
| SEC-USR-PWD | 48 | X(08) | password_hash | VARCHAR(100) | rtrim, bcrypt (`crypt(pwd, gen_salt('bf'))`); plain text never stored |
| SEC-USR-TYPE | 56 | X(01) | user_type | CHAR(1) CHECK A/U | none |
| SEC-USR-FILLER | 57 | X(23) | filler | CHAR(23) | spaces → '' |
| — | — | — | user_security_id | BIGINT identity PK | generated |
| — | — | — | created_at / updated_at | TIMESTAMP | `now()` / trigger |

No COMP / COMP-3 fields; no dates. No foreign keys: USRSEC has no relationship to other CardDemo files.

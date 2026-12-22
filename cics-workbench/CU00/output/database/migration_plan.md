# Migration plan — USRSEC
1. **Extract**: REPRO `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` to a FB 80 flat file (IDCAMS REPRO, as DUSRSECJ STEP03 in reverse); transfer binary; convert EBCDIC (cp037) → UTF-8.
2. **Transform**: `load_usrsec.py copy <extract>` slices CSUSR01Y offsets, rtrims names/passwords; reject records whose type is not A/U or whose key is blank/duplicate.
3. **Load**: `COPY … WITH (FORMAT csv)` into a staging table, then `INSERT … SELECT crypt(pwd, gen_salt('bf'))` into `user_security` (exact commands in `../../README.md`).
4. **Validate**: `validate.sql` (count, MD5 over ID|first|last|type in C collation, unhashed passwords = 0, duplicate keys = 0) vs `load_usrsec.py hash <extract>` (pass the same extract to both; omitting it uses the DUSRSECJ seed).

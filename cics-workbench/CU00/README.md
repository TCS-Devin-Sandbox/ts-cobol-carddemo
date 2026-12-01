# CICS workbench run — CU00 (COUSR00C, List Users)

Outputs of the CICS modernization workbench phases (rule `workbench-orchestration-for-cics`) for one transaction.
Start with [`output/workbench-report.md`](output/workbench-report.md).

Regenerate (Python 3, stdlib only, from this folder):

```sh
python3 build_analysis.py && python3 build_groups.py && python3 build_audit.py
```

Apply and validate the database artefacts against a scratch PostgreSQL 15 (`EXTRACT` = converted USRSEC REPRO file; leave empty to use the DUSRSECJ seed):

```sh
docker run -d --name cu00-pg -e POSTGRES_PASSWORD=pw postgres:15-alpine
P="docker exec -i cu00-pg psql -v ON_ERROR_STOP=1 -U postgres -q"
$P < output/schema/000_master_migration.sql
python3 output/database/load_usrsec.py copy $EXTRACT | $P -c "CREATE EXTENSION IF NOT EXISTS pgcrypto; CREATE TEMP TABLE stg(user_id char(8), first_name text, last_name text, pwd text, user_type char(1));" -c "\copy stg FROM STDIN WITH (FORMAT csv)" -c "INSERT INTO carddemo_useradmin.user_security(user_id,first_name,last_name,password_hash,user_type) SELECT user_id,first_name,last_name,crypt(pwd,gen_salt('bf')),user_type FROM stg;"
python3 output/database/load_usrsec.py hash $EXTRACT   # source count + md5
$P -A -t < output/database/validate.sql        # target count + md5, unhashed, duplicates
```

Nothing under `app/`, `carddemo-online-api/` or `carddemo-online-ui/` is changed by this run.

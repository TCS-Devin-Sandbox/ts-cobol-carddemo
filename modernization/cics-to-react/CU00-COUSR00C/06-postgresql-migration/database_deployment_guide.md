# Deployment guide - PostgreSQL 16

```sh
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f schema.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -v usrsec_file=USRSEC.PS.txt -f migration_scripts.sql
psql "$DATABASE_URL" -f validation_queries.sql
```

Run `schema.sql` from this directory (it uses `\i`). Requires `pgcrypto`. RDS sizing per environment: `rds_configuration.json`.
Node.js `pg` pool: `{ max: 20, idleTimeoutMillis: 30000, connectionTimeoutMillis: 2000 }`.

# Stage 1 — Environment Setup Report (02-environment-setup-skill-cics)

Workload: CICS transaction **CU00** — program `COUSR00C.cbl`, mapset `COUSR00.bms` (map `COUSR0A`)
Host: Ubuntu 22.04.5 LTS · Executed: 2026-12-02 (IST)

## Prerequisite Matrix

| Component | Required Version | Installed Version | Status |
|---|---|---|---|
| Python | >=3.10 | 3.12.16 (venv `~/venvs/cics-modernization`) | PASS |
| Java | 17 | OpenJDK 17 (`/usr/lib/jvm/java-17-openjdk-amd64`); OpenJDK 21 also present | PASS |
| Maven | 3.9+ | Apache Maven 3.9.9 (`/home/ubuntu/apache-maven-3.9.9`) | PASS |
| Node.js | 22.x | v22.23.5 via nvm (`nvm use 22`); v24.22.2 remains nvm default for the repo | PASS |
| npm | 10+ | 10.x | PASS |
| PostgreSQL | 15+ | 15.20 (PGDG), cluster `15/main`, port **5433** | PASS |
| React Tooling | Latest | create-vite (React template) + Vite build | PASS |
| Docker | n/a (repo harness) | 29.9.2 | PASS |

## Installation Log

- `apt-get install` curl wget git unzip zip build-essential python3-venv python3-pip jq postgresql postgresql-contrib.
- Ubuntu 22.04 ships PostgreSQL 14; skill requires 15+ → added PGDG apt repo, installed `postgresql-15`, dropped the empty 14 cluster, created cluster `15/main` on **port 5433** (5432 is reserved for the repo's `docker compose` Postgres 15 service).
- Database `migrationdb`, role `migrationuser` (password per skill), owner + ALL PRIVILEGES granted; verified login over TCP.
- Python venv `~/venvs/cics-modernization`: pyyaml 6.0.4, pandas 3.1.2, jinja2 3.1.6, pytest 9.2.0, pytest-bdd 9.0.1, sqlalchemy 2.1.9, psycopg2-binary 2.9.13, networkx 3.7, openpyxl 3.1.5.
- Node 22 installed side-by-side with nvm (`nvm install 22`) so the repo's existing Node 24 toolchain is untouched.
- Workspace `~/modernization-workspace/{input,output,specifications,generated-code/{backend,frontend},reports,logs}`; COUSR00 sources copied to `input/`; `output/COUSR00` → this workbench folder.
- `~/.bashrc` extended with JAVA_HOME (17), MAVEN_HOME, NODE_ENV, PATH, MODERNIZATION_HOME.

## Environment File

```bash
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export MAVEN_HOME=/home/ubuntu/apache-maven-3.9.9
export NODE_ENV=development
export PATH=$JAVA_HOME/bin:$PATH
export PATH=$MAVEN_HOME/bin:$PATH
export MODERNIZATION_HOME=$HOME/modernization-workspace
# Node 22 for generated projects:  source ~/.nvm/nvm.sh && nvm use 22
# PostgreSQL: postgresql://migrationuser@localhost:5433/migrationdb
```

## Validation Evidence

| Check | Command | Result |
|---|---|---|
| Java | `java -version` (JAVA_HOME=17) | OpenJDK 17 |
| Maven | `mvn -version` | Apache Maven 3.9.9 |
| Node.js / npm | `node -v` / `npm -v` | v22.23.5 / 10.x |
| Python | `python --version` (venv) | 3.12.16 |
| PostgreSQL | `systemctl is-active postgresql@15-main`; `psql -p 5433 -U migrationuser -c 'select version()'` | active; PostgreSQL 15.20 |
| React | `create-vite --template react && npm install && npm run build` | `✓ built in 119ms` (dist/index-*.js 221.92 kB) |
| Spring/Maven | `mvn archetype:generate … maven-archetype-quickstart && mvn clean package` | `Tests run: 1, Failures: 0` · **BUILD SUCCESS** |

## Known Issues

| Issue | Resolution | Final Status |
|---|---|---|
| apt lock held by a background apt process at start | Waited for lock release, re-ran install | Resolved |
| Ubuntu 22.04 default PostgreSQL is 14 (< 15) | Installed PostgreSQL 15 from PGDG | Resolved |
| Port 5432 is used by the repo's docker-compose Postgres | Native PG15 on port 5433 | Resolved |
| Skill step 5 (`git config --global user.name/email`) | Skipped intentionally: Devin's commit identity is preconfigured and must not be overridden | Deviation (documented) |
| Node 24 is the repo/nvm default; skill requires 22.x | Node 22 installed alongside; use `nvm use 22` for generated projects | Resolved |

**Stage status: COMPLETED** — all validations passed; downstream stages may run.

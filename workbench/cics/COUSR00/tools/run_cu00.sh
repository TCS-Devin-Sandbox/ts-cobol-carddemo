#!/usr/bin/env bash
# CU00 (COUSR00C) end-to-end run: environment validation (02-environment-setup-skill-cics),
# start Spring Boot API + React UI, exercise the List Users job, run all validation suites, write report.
# Exit status is the number of failed checks (0 = all passed).
set -u -o pipefail
WB=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
REPO=$(git -C "$WB" rev-parse --show-toplevel)
OUT=$WB/run
UI_HOST=${UI_HOST:-127.0.0.1}
mkdir -p "$OUT"
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export PATH=$JAVA_HOME/bin:/home/ubuntu/apache-maven-3.9.9/bin:$PATH
export NVM_DIR=$HOME/.nvm; . "$NVM_DIR/nvm.sh" >/dev/null; nvm use 22 >/dev/null
# Local-only workbench DB credential; override with PGPASSWORD in the environment.
export PGPASSWORD=${PGPASSWORD:-migration123}
PSQL="psql -h localhost -p 5433 -U migrationuser -d migrationdb -tA"
rm -f "$OUT"/{bdd_results.xml,api_tests.txt,ui_tests.txt,cu00_job_output.json,cu00_job_transcript.txt,run_report.md}
declare -A R
hdr() { printf '\n\033[1;36m==================== %s ====================\033[0m\n' "$1"; }
res() { R["$1"]="$2"; if [ "$2" = PASS ]; then printf '\033[1;32m[PASS]\033[0m %s\n' "$1"; else printf '\033[1;31m[%s]\033[0m %s\n' "$2" "$1"; fi; }
chk() { local name=$1; shift; if "$@"; then res "$name" PASS; else res "$name" FAIL; fi; }
stop_previous() {
  for f in "$OUT/api.pid" "$OUT/ui.pid"; do
    [ -f "$f" ] && kill "$(cat "$f")" 2>/dev/null; rm -f "$f"
  done
}

hdr "1. ENVIRONMENT VALIDATION (02-environment-setup-skill-cics)"
lsb_release -ds
python3 --version
java -version 2>&1 | grep -v NOTE | head -1; chk "Java 17" bash -o pipefail -c "java -version 2>&1 | grep -q 'version \"17'"
mvn -version 2>&1 | grep -v NOTE | head -1; chk "Maven 3.9+" bash -o pipefail -c "mvn -version 2>&1 | grep -q 'Apache Maven 3.9'"
echo "node $(node -v) / npm $(npm -v)"; chk "Node.js 22.x / npm 10+" bash -o pipefail -c "node -v | grep -q '^v22' && npm -v | grep -q '^1[0-9]'"
~/venvs/cics-modernization/bin/python --version; chk "Python venv packages" ~/venvs/cics-modernization/bin/python -c "import yaml,pandas,jinja2,pytest,pytest_bdd,sqlalchemy,psycopg2,networkx,openpyxl"
pg_lsclusters | sed -n 2p; chk "PostgreSQL 15 (:5433 migrationdb)" bash -o pipefail -c "$PSQL -c 'select 1' >/dev/null"
echo "--- React build (carddemo-online-ui) ---"
chk "React build" bash -o pipefail -c "cd '$REPO/carddemo-online-ui' && rm -rf dist && npm run build 2>&1 | tail -4"
echo "--- Spring Boot build (carddemo-online-api, Java 17) ---"
chk "Spring Boot build" bash -o pipefail -c "cd '$REPO/carddemo-online-api' && rm -f target/*.jar && mvn -B -q -DskipTests package 2>&1 | grep -E 'ERROR|BUILD' | head -5; ls target/carddemo-online-api-*.jar"

hdr "2. START TARGET APPLICATION"
(cd "$REPO" && docker compose up -d --wait postgres 2>&1 | tail -1)
stop_previous
for i in $(seq 1 20); do curl -s localhost:8080 >/dev/null || curl -s localhost:5173 >/dev/null || break; sleep 1; done
chk "Ports 8080/5173 free before launch" bash -o pipefail -c "! curl -s localhost:8080 >/dev/null && ! curl -s localhost:5173 >/dev/null"
JAR=$(ls "$REPO"/carddemo-online-api/target/carddemo-online-api-*.jar 2>/dev/null | grep -v original | head -1)
(cd "$REPO/carddemo-online-api" || exit; SPRING_PROFILES_ACTIVE=dev setsid nohup java -jar "$JAR" > "$OUT/api.log" 2>&1 < /dev/null & echo $! > "$OUT/api.pid")
(cd "$REPO/carddemo-online-ui" || exit; setsid nohup ./node_modules/.bin/vite --host "$UI_HOST" > "$OUT/ui.log" 2>&1 < /dev/null & echo $! > "$OUT/ui.pid")
for i in $(seq 1 60); do curl -sf localhost:8080/actuator/health >/dev/null && break; sleep 2; done
for i in $(seq 1 30); do curl -sf localhost:5173 >/dev/null && break; sleep 1; done
echo "API  : http://localhost:8080  $(curl -s localhost:8080/actuator/health)"; chk "Spring Boot API running (:8080)" curl -sf localhost:8080/actuator/health -o /dev/null
echo "UI   : http://$UI_HOST:5173"; chk "React UI running (:5173)" curl -sf localhost:5173 -o /dev/null

hdr "3. EXECUTE JOB CU00 / COUSR00C (List Users) ON TARGET"
{
TOK=$(curl -s -XPOST localhost:8080/api/auth/login -H 'Content-Type: application/json' -d '{"userId":"admin","password":"admin123"}' | jq -r .token)
echo "Sign-on CC00 (admin) -> JWT acquired: ${TOK:0:24}..."
show() { echo "--- $1  ->  GET /api/admin/users?$2"; curl -s "localhost:8080/api/admin/users?$2" -H "Authorization: Bearer $TOK" | jq -c --arg step "$1" --arg query "$2" '{step: $step, query: $query, response: .}' | tee -a "$OUT/cu00_job_output.ndjson" | jq -r '.response | "Page rows: \(.rows|length)  firstKey=\(.firstKey)  lastKey=\(.lastKey)  hasNext=\(.hasNext)  message=\(.message)", (.rows[] | "  \(.userId)  \(.firstName|.[0:20])  \(.lastName|.[0:20])  \(.userType)")'; }
rm -f "$OUT/cu00_job_output.ndjson"
show "ENTER (initial, blank search)" "startId="
show "ENTER search 'USER'" "startId=USER"
show "PF8 forward after ADMIN001" "startId=&after=ADMIN001"
show "PF7 backward before USER" "startId=&before=USER"
show "Search beyond last key" "startId=ZZZZZZZZ"
echo "--- Non-admin access (Q-CU00-07): HTTP $(curl -s -o /dev/null -w '%{http_code}' localhost:8080/api/admin/users -H "Authorization: Bearer $(curl -s -XPOST localhost:8080/api/auth/login -H 'Content-Type: application/json' -d '{"userId":"user","password":"user123"}' | jq -r .token)")"
echo "--- No token: HTTP $(curl -s -o /dev/null -w '%{http_code}' localhost:8080/api/admin/users)"
} 2>&1 | tee "$OUT/cu00_job_transcript.txt"
jq -s . "$OUT/cu00_job_output.ndjson" > "$OUT/cu00_job_output.json" && rm -f "$OUT/cu00_job_output.ndjson"

hdr "4. VALIDATION SUITES"
echo "--- 4a. BDD (validation/features/generated.feature) against running API ---"
chk "BDD 11 scenarios" bash -o pipefail -c "cd '$WB/validation/steps' && ~/venvs/cics-modernization/bin/python -m pytest test_steps.py -v -p no:cacheprovider --junitxml='$OUT/bdd_results.xml' 2>&1 | grep -E 'PASSED|FAILED|ERROR|passed|failed'"
echo "--- 4b. Spring Boot integration tests (UserAdminIntegrationTest, Testcontainers) ---"
chk "API UserAdminIntegrationTest" bash -o pipefail -c "cd '$REPO/carddemo-online-api' && mvn -B -Dtest=UserAdminIntegrationTest -Dsurefire.failIfNoSpecifiedTests=false test 2>&1 | grep -E 'Tests run:|BUILD' | tail -3 | tee '$OUT/api_tests.txt'; grep -q 'BUILD SUCCESS' '$OUT/api_tests.txt'"
echo "--- 4c. React tests (UserAdminPages.test.tsx) + lint + typecheck ---"
chk "React UserAdminPages tests" bash -o pipefail -c "cd '$REPO/carddemo-online-ui' && npm run -s lint && npm run -s typecheck && npx vitest run src/pages/UserAdminPages.test.tsx 2>&1 | grep -E '✓|×|Test Files|Tests ' | tee '$OUT/ui_tests.txt'"
git -C "$REPO" checkout -q carddemo-online-ui/tsconfig.tsbuildinfo 2>/dev/null
echo "--- 4d. Database validation (workbench schema on PostgreSQL 15 :5433) ---"
DBSTAT=$($PSQL -c "select 'rows='||count(*)||' admins='||count(*) filter (where user_type='A')||' bcrypt='||bool_and(password_hash like '\$2%') from carddemo.user_security")
echo "$DBSTAT"
$PSQL -c "explain select user_id from carddemo.user_security where user_id > 'ADMIN005' order by user_id limit 11" | sed -n 2p
chk "Database schema + data" test "$DBSTAT" = "rows=10 admins=5 bcrypt=true"

hdr "5. FINAL RESULT"
PASS=0; FAIL=0; { echo "# CU00 (COUSR00C) Run Report"; echo; echo "Run: $(TZ=Asia/Calcutta date '+%Y-%m-%d %H:%M:%S IST')  ·  API http://localhost:8080  ·  UI http://$UI_HOST:5173"; echo; echo "| Check | Result |"; echo "|---|---|"; } > "$OUT/run_report.md"
for k in "Java 17" "Maven 3.9+" "Node.js 22.x / npm 10+" "Python venv packages" "PostgreSQL 15 (:5433 migrationdb)" "React build" "Spring Boot build" "Ports 8080/5173 free before launch" "Spring Boot API running (:8080)" "React UI running (:5173)" "BDD 11 scenarios" "API UserAdminIntegrationTest" "React UserAdminPages tests" "Database schema + data"; do
  v=${R[$k]:-SKIPPED}; echo "| $k | $v |" >> "$OUT/run_report.md"; [ "$v" = PASS ] && PASS=$((PASS+1)) || FAIL=$((FAIL+1)); printf '%-40s %s\n' "$k" "$v"; done
{ echo; echo "**Total: $PASS passed, $FAIL failed.**"; echo; echo "## CU00 job output (target)"; echo; echo '```'; cat "$OUT/cu00_job_transcript.txt"; echo '```'; echo; echo "## Validation details"; echo; echo '```'; cat "$OUT/api_tests.txt" "$OUT/ui_tests.txt" 2>/dev/null; echo "Database: $DBSTAT"; echo '```'; echo; echo "Artifacts: console.log, cu00_job_output.json, bdd_results.xml, api_tests.txt, ui_tests.txt, api.log, ui.log"; } >> "$OUT/run_report.md"
printf '\n\033[1;%sm TOTAL: %d passed, %d failed \033[0m\n' "$([ $FAIL = 0 ] && echo 42 || echo 41)" $PASS $FAIL
echo "Report: $OUT/run_report.md"
echo "CU00-RUN-COMPLETE"
exit "$FAIL"

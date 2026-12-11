#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo_root"

usage() {
  echo "Usage: bash scripts/run_load_test.sh {10|25|50|all}"
  echo "Optional: LOADTEST_RUN_TIME=6m LOADTEST_SPAWN_RATE=2"
}

if [[ $# -ne 1 ]]; then
  usage >&2
  exit 2
fi

case "$1" in
  10|25|50)
    user_counts=("$1")
    ;;
  all)
    user_counts=(10 25 50)
    ;;
  *)
    usage >&2
    exit 2
    ;;
esac

project_name="salesgenie-loadtest"
run_time="${LOADTEST_RUN_TIME:-6m}"
spawn_rate="${LOADTEST_SPAWN_RATE:-2}"

export POSTGRES_DB=salesgenie_loadtest
export POSTGRES_HOST_PORT="${POSTGRES_HOST_PORT:-25432}"
export BACKEND_HOST_PORT="${BACKEND_HOST_PORT:-28001}"
mkdir -p reports/load-tests

compose() {
  docker compose -p "$project_name" "$@"
}

echo "Starting isolated load-test PostgreSQL and backend services..."
compose up -d --build postgres backend

healthy=0
for attempt in $(seq 1 90); do
  if compose exec -T backend python -c \
    'import urllib.request; urllib.request.urlopen("http://127.0.0.1:8000/health", timeout=2)' \
    >/dev/null 2>&1; then
    healthy=1
    break
  fi
  sleep 2
done

if [[ "$healthy" -ne 1 ]]; then
  echo "Backend did not become healthy. Inspect the isolated load-test services with:" >&2
  echo "  docker compose -p $project_name ps" >&2
  exit 1
fi

credentials="$(compose exec -T backend python -m tools.prepare_load_test)"
IFS='|' read -r LOCUST_USER_EMAIL LOCUST_USER_PASSWORD <<<"$credentials"
if [[ -z "$LOCUST_USER_EMAIL" || -z "$LOCUST_USER_PASSWORD" ]]; then
  echo "Load-test account provisioning did not return credentials." >&2
  exit 1
fi
export LOCUST_USER_EMAIL LOCUST_USER_PASSWORD

compose --profile load build locust

timestamp="$(date -u +%Y%m%dT%H%M%SZ)"
for users in "${user_counts[@]}"; do
  result_prefix="/results/locust-${timestamp}-${users}-users"
  echo "Running ${users} virtual users for ${run_time} (spawn rate ${spawn_rate}/s)..."
  compose --profile load run --rm locust \
    --headless \
    --only-summary \
    --host http://backend:8000 \
    --users "$users" \
    --spawn-rate "$spawn_rate" \
    --run-time "$run_time" \
    --stop-timeout 30 \
    --csv "$result_prefix" \
    --csv-full-history \
    --html "${result_prefix}.html"
done

unset LOCUST_USER_EMAIL LOCUST_USER_PASSWORD
echo "Load-test results saved under reports/load-tests/."
echo "The isolated database is retained for repeat runs. Stop its containers with:"
echo "  docker compose -p $project_name down"

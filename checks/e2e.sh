#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
dir=$(mktemp -d)
export HTTP_PORT=${E2E_PORT:-18662}
export POSTGRES_DB=selab POSTGRES_USER=lab6
export POSTGRES_PASSWORD=$(openssl rand -hex 20)
compose=(docker compose -p "selab6ui$$" -f "$dir/docker-compose.yml")
cleanup() {
  "${compose[@]}" down -v >/dev/null || true # only the disposable E2E database
  python3 -c 'import shutil,sys;shutil.rmtree(sys.argv[1])' "$dir"
}
python3 checks/prepare-e2e.py "$dir"
trap cleanup EXIT
"${compose[@]}" up -d --build --wait
if ! BASE_URL="http://127.0.0.1:$HTTP_PORT" node checks/course.js; then
  "${compose[@]}" logs --no-color || true
  exit 1
fi

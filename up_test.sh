#!/usr/bin/env bash
# Runs the whole test suite in containers against a disposable database,
# then removes the test stack. Exits with pytest's exit code.
set -euo pipefail
cd "$(dirname "$0")"

# Own project name, so this never touches the development stack
COMPOSE=(docker compose -f docker-compose.test.yml -p notifications-test)

cleanup() {
  "${COMPOSE[@]}" down -v --remove-orphans
}
trap cleanup EXIT

"${COMPOSE[@]}" up --build --exit-code-from tests
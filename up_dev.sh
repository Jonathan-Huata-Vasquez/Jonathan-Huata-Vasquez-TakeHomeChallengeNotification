#!/usr/bin/env bash
# Starts the development stack: database, migrations and API.
# Logs stay in the terminal; stop everything with Ctrl+C.
set -euo pipefail
cd "$(dirname "$0")"

# First run after cloning: create .env from the example (local development values only)
if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env from .env.example"
fi

echo "API docs: http://localhost:8000/docs"
docker compose up --build
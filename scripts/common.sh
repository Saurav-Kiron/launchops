#!/usr/bin/env bash
set -Eeuo pipefail
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd "$ROOT"
dc() { docker compose --env-file "$ROOT/.env" -f "$ROOT/compose.yaml" "$@"; }
load_env() { set -a; source "$ROOT/.env"; set +a; }

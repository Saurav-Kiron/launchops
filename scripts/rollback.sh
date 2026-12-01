#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
image=$(cat "$ROOT/.previous-image")
[[ -n "$image" ]] || { echo 'No previous successful release exists'; exit 1; }
exec bash "$ROOT/scripts/deploy.sh" "$image"

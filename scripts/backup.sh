#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
exec 9>/var/lock/launchops-operation.lock
flock -n 9 || { echo 'Another operation is running'; exit 1; }
load_env
file=$(mktemp /tmp/launchops-XXXXXXXX.dump)
trap 'rm -f "$file"' EXIT
dc exec -T db pg_dump -U launchops -d launchops -Fc > "$file"
[[ -s "$file" ]]
key="backups/$(date -u +%Y%m%dT%H%M%SZ).dump"
aws s3 cp "$file" "s3://$BACKUP_BUCKET/$key" --sse AES256 --only-show-errors
echo "Backup stored: $key"

#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
key=${1:?Supply backups/YYYYMMDDTHHMMSSZ.dump}
[[ "$key" =~ ^backups/[0-9]{8}T[0-9]{6}Z\.dump$ ]] || exit 2
[[ ${2:-} == REPLACE-DATABASE ]] || { echo 'Second argument must be REPLACE-DATABASE'; exit 2; }
exec 9>/var/lock/launchops-operation.lock
flock -n 9 || { echo 'Another operation is running'; exit 1; }
load_env
export APP_IMAGE=$(cat .current-image)
export APP_VERSION="${APP_IMAGE##*:}"
file=$(mktemp /tmp/launchops-restore-XXXXXXXX.dump)
trap 'rm -f "$file"' EXIT
aws s3 cp "s3://$BACKUP_BUCKET/$key" "$file" --only-show-errors
docker run --rm -i postgres:16-alpine pg_restore --list < "$file" > /dev/null
# Make a fresh safety backup before replacing data; fail closed if it fails.
dc exec -T db pg_dump -U launchops -d launchops -Fc | aws s3 cp - \
  "s3://$BACKUP_BUCKET/backups/$(date -u +%Y%m%dT%H%M%SZ).dump" --sse AES256
dc stop app
# Leave app stopped if restoration fails, rather than expose partially restored data.
dc exec -T db pg_restore -U launchops -d launchops --clean --if-exists \
  --no-owner --exit-on-error --single-transaction < "$file"
dc up -d --no-build --wait --wait-timeout 120
echo 'Restore completed. Check the UI and application counts.'

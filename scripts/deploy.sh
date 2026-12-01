#!/usr/bin/env bash
# Run on the EC2 host as root, after the deployment bundle is extracted.
source "$(dirname "$0")/common.sh"
exec 9>/var/lock/launchops-operation.lock
flock -n 9 || { echo 'Another operation is running'; exit 1; }
image=${1:?Supply the ECR image URI with its commit tag}
[[ "$image" =~ ^[0-9]{12}\.dkr\.ecr\.[a-z0-9-]+\.amazonaws\.com/launchops:[a-f0-9]{40}$ ]] || exit 2
load_env
registry=${image%%/*}
aws ecr get-login-password --region "$AWS_REGION" | docker login --username AWS --password-stdin "$registry"
previous=$(cat .current-image 2>/dev/null || true)
export APP_IMAGE="$image" APP_VERSION="${image##*:}"
dc pull app db proxy
recover() {
  echo 'Deployment failed. Attempting previous application image.'
  if [[ -n "$previous" ]]; then
    export APP_IMAGE="$previous" APP_VERSION="${previous##*:}"
    dc up -d --no-build --wait --wait-timeout 120 || true
  fi
  exit 1
}
dc up -d --no-build --wait --wait-timeout 180 || recover
curl --fail --silent --retry 5 --retry-delay 3 http://127.0.0.1/health/ready || recover
printf '%s\n' "$previous" > .previous-image
printf '%s\n' "$image" > .current-image
echo 'Deployment healthy.'

"""Send a bounded SSM command and surface its actual result to GitHub Actions."""
import json
import os
import re
import subprocess
import sys
import time


def aws(*args):
    return json.loads(subprocess.check_output(["aws", *args, "--output", "json"], text=True))


mode = sys.argv[1] if len(sys.argv) > 1 else "deploy"
if mode not in {"deploy", "rollback", "backup", "restore"}:
    raise SystemExit("Unknown operation")
instance = os.environ["INSTANCE_ID"]
bucket = os.environ["ARTIFACT_BUCKET"]
sha = os.environ["GITHUB_SHA"]
if not re.fullmatch(r"[a-f0-9]{40}", sha):
    raise SystemExit("Invalid commit")
if mode == "deploy":
    image = os.environ["APP_IMAGE"]
    if not re.fullmatch(
        r"[0-9]{12}\.dkr\.ecr\.[a-z0-9-]+\.amazonaws\.com/launchops:[a-f0-9]{40}", image
    ):
        raise SystemExit("Invalid image")
    commands = [
        "set -eu",
        "install -d -m 700 /opt/launchops",
        f"aws s3 cp s3://{bucket}/releases/{sha}.tar.gz /tmp/launchops-release.tar.gz",
        "tar -xzf /tmp/launchops-release.tar.gz -C /opt/launchops",
        "cd /opt/launchops",
        "/opt/launchops-tools/bin/ansible-playbook -i localhost, -c local ansible/playbook.yml",
        f"bash scripts/deploy.sh {image}",
    ]
else:
    command = f"bash /opt/launchops/scripts/{mode}.sh"
    if mode == "restore":
        key = os.environ["BACKUP_KEY"]
        if not re.fullmatch(r"backups/[0-9]{8}T[0-9]{6}Z\.dump", key):
            raise SystemExit("Invalid backup key")
        if os.environ.get("CONFIRM_RESTORE") != "REPLACE-DATABASE":
            raise SystemExit("Restore confirmation missing")
        command += f" {key} REPLACE-DATABASE"
    commands = ["set -eu", command]
result = aws(
    "ssm", "send-command", "--instance-ids", instance,
    "--document-name", "AWS-RunShellScript",
    "--parameters", json.dumps({"commands": commands, "executionTimeout": ["900"]}),
    "--cloud-watch-output-config", json.dumps({
        "CloudWatchLogGroupName": "/launchops/ssm", "CloudWatchOutputEnabled": True
    }),
)
command_id = result["Command"]["CommandId"]
print("SSM command:", command_id, flush=True)
deadline = time.monotonic() + 960
while time.monotonic() < deadline:
    time.sleep(5)
    try:
        result = aws("ssm", "get-command-invocation", "--command-id", command_id,
                     "--instance-id", instance)
    except subprocess.CalledProcessError:
        continue  # SSM may need a few seconds to make the invocation visible.
    if result["Status"] in {"Pending", "InProgress", "Delayed"}:
        continue
    print(result.get("StandardOutputContent", ""))
    print(result.get("StandardErrorContent", ""), file=sys.stderr)
    raise SystemExit(0 if result["Status"] == "Success" else 1)
raise SystemExit("Timed out waiting for SSM; inspect the AWS console before retrying")

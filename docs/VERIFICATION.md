# Verification record

Prepared December 1, 2026. This file separates implementation from demonstrated operation.

## Local application checks

- Python 3.13.17 on Windows; application dependencies installed in an isolated virtual environment.
- `pytest -q`: **6 passed**. Covered authentication, validation, CRUD, pagination, missing IDs, readiness, simulated database failure, and persistence across requests.
- Ruff: passed.
- YAML and Terraform HCL parser checks: passed.
- Bash scripts: syntax checked using Git Bash.
- Terraform 1.9.8 with AWS provider 6.74.0: `terraform validate` passed; formatting checked.
- FastAPI's test client currently emits an upstream deprecation warning about its HTTPX backend; tests still pass.

## GitHub checks

The CI workflow runs Python checks, Terraform validation, PostgreSQL/Docker/Nginx smoke tests, and a critical-vulnerability scan. A badge is a current status indicator, not permanent evidence of all cloud operations.

The [initial GitHub CI run](https://github.com/Saurav-Kiron/launchops/actions/runs/46633460995) completed successfully for commit `9b7c969bb7f26f8007e9e5aaf973344dc7d547c1`:

- `test`: passed Python tests/lint, all Bash syntax checks, Ansible syntax check, YAML/HCL parsing.
- `terraform`: passed formatting, provider initialization, and provider-aware validation on Linux.
- `container`: built the image, started PostgreSQL/API/Nginx with health checks, passed authenticated real-HTTP create/read/update/delete smoke tests, and passed the configured Trivy gate.

After that run, GitHub Actions were updated to maintained release versions to remove a Node runtime deprecation annotation. The repository's Actions page shows the check result for subsequent commits.

## Cloud operation boundary

No AWS account credentials or configured environment were provided for a live deployment. No cloud infrastructure was provisioned during repository authoring. The following remain to be demonstrated in the learner's AWS account:

- Terraform plan/apply against the intended account.
- EC2 bootstrap, Ansible run, OIDC trust, IAM permissions, and SSM connectivity.
- Actual ECR release and end-to-end browser access.
- Successful and deliberately failed release with recovery.
- Backup upload and A/B restore drill.
- CloudWatch metric/alarm and confirmed SNS delivery.
- Cleanup through Terraform and billing verification.

Docker, AWS CLI, and a container engine were not installed on the authoring computer. Container integration was successfully exercised on GitHub's Ubuntu runner. Static validation and container integration cannot prove live AWS behavior.

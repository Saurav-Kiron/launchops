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

The CI workflow runs Python checks, Terraform validation, PostgreSQL/Docker/Nginx smoke tests, and a critical-vulnerability scan. The final run result is recorded below after publishing. A badge is a current status indicator, not permanent evidence of all cloud operations.

## Cloud operation boundary

No AWS account credentials or configured environment were provided for a live deployment. No cloud infrastructure was provisioned during repository authoring. The following remain to be demonstrated in the learner's AWS account:

- Terraform plan/apply against the intended account.
- EC2 bootstrap, Ansible run, OIDC trust, IAM permissions, and SSM connectivity.
- Actual ECR release and end-to-end browser access.
- Successful and deliberately failed release with recovery.
- Backup upload and A/B restore drill.
- CloudWatch metric/alarm and confirmed SNS delivery.
- Cleanup through Terraform and billing verification.

Docker, AWS CLI, and a container engine were not installed on the authoring computer. Container integration is delegated to the committed GitHub CI workflow. Static validation cannot prove live AWS behavior.

# LaunchOps

[![CI](https://github.com/Saurav-Kiron/launchops/actions/workflows/ci.yml/badge.svg)](https://github.com/Saurav-Kiron/launchops/actions/workflows/ci.yml)

**Automated application delivery and operations on AWS.**

LaunchOps implements a containerized application delivery pipeline using Terraform, Ansible, GitHub Actions, and AWS Systems Manager. A FastAPI application tracker provides an authenticated workload for validating deployments, persistence, health checks, and recovery procedures.

## Engineering scope

| Area | Implementation |
|---|---|
| Application | FastAPI REST API, browser interface, PostgreSQL persistence, validated CRUD operations |
| Container runtime | Docker Compose, Nginx reverse proxy, readiness checks, persistent database volume |
| Infrastructure | Terraform-managed VPC, EC2, ECR, S3, IAM, CloudWatch, and SNS |
| Configuration | Ansible host configuration, generated runtime credentials, scheduled operations |
| Continuous integration | Python tests, Ruff, Bash and Ansible checks, Terraform validation, container smoke tests |
| Release delivery | Explicitly triggered workflow, immutable commit-tagged images, Trivy vulnerability gate |
| Cloud authentication | GitHub OIDC for temporary AWS credentials; instance-role access on EC2 |
| Operations | SSM command execution, application rollback, database backup/restore, readiness and CPU alarms |

## Architecture

```mermaid
flowchart TB
    GitHub[GitHub repository] --> CI[Tests, validation, container integration]
    CI --> Release[Release workflow]
    Release --> ECR[Amazon ECR: commit-tagged images]
    Release --> S3[Private S3: deployment artifacts]
    Release --> SSM[AWS Systems Manager]
    SSM --> Ansible[Ansible host configuration]
    Ansible --> Compose[Docker Compose deployment]
    ECR --> Compose
    S3 --> Compose
    subgraph Host[EC2 instance in restricted-access VPC subnet]
      Compose --> API
      Browser[Authorized client] --> Nginx[Nginx reverse proxy]
      Nginx --> API[FastAPI application]
      API --> DB[(PostgreSQL persistent volume)]
      Backup[Scheduled database backup] --> DB
      Health[Readiness probe]
    end
    Backup --> S3Backup[Private S3: database backups]
    Health --> CloudWatch[CloudWatch metrics and alarms]
    CloudWatch --> SNS[SNS notification topic]
```

The instance has no inbound SSH rule. Deployments and operational commands use Systems Manager. The database and API have no published host ports; HTTP traffic enters through Nginx.

## Validation status

**Application and container integration verified in GitHub Actions.** The [verification record](docs/VERIFICATION.md) links to successful runs and distinguishes tested behavior from cloud acceptance checks.

AWS infrastructure and operational automation are implemented and statically validated. A live AWS environment, release, rollback, restore drill, and alarm delivery have not yet been demonstrated. CI does not provision cloud resources.

## Run locally

Requirements: Python 3.12+, Docker Engine or Docker Desktop with Linux containers, and Docker Compose v2.

```bash
git clone https://github.com/Saurav-Kiron/launchops.git
cd launchops
python scripts/init_env.py
docker compose up --build -d --wait
python scripts/smoke.py
```

Open <http://localhost:8080> and enter the generated `API_KEY` from your local `.env`. Runtime credentials are excluded from version control. The smoke test creates, reads, updates, and removes a record through Nginx and PostgreSQL.

```bash
docker compose ps
docker compose logs --tail=50
docker compose down
```

`docker compose down` preserves database storage. Adding `-v` deletes the database volume.

## API

Interactive API documentation is available at `/docs`. Application routes require the `X-API-Key` header.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health/live` | Process health and application version |
| GET | `/health/ready` | Database connectivity; returns 503 on failure |
| GET | `/api/applications` | Paginated application records |
| POST | `/api/applications` | Create an application |
| PUT | `/api/applications/{id}` | Replace application fields |
| DELETE | `/api/applications/{id}` | Delete an application |

```json
{"company":"Example Company","role":"DevOps Engineer","status":"Applied"}
```

Allowed statuses: `Applied`, `Interview`, `Offer`, `Rejected`.

## Development checks

```bash
python -m venv .venv
# Linux/macOS; on Windows use .venv\Scripts\python.exe instead.
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
.venv/bin/ruff check .
.venv/bin/python scripts/validate_config.py
terraform -chdir=infra init -backend=false
terraform -chdir=infra fmt -check
terraform -chdir=infra validate
```

CI also performs an Ansible syntax check, starts the full container stack, exercises authenticated CRUD against PostgreSQL, and scans the application image. The vulnerability gate blocks known CRITICAL findings with available fixes; passing it is not a claim that every vulnerability is absent.

## AWS configuration

Requirements: an authorized AWS identity, AWS CLI v2, Terraform 1.9–1.x, and permission to create the resources declared in `infra/`.

1. Copy `infra/terraform.tfvars.example` to `infra/terraform.tfvars`.
2. Set `allowed_cidr` to the operator's public IPv4 `/32` and confirm `github_repository`.
3. If the AWS account already has a GitHub OIDC provider, set `existing_oidc_provider_arn` to reuse it.
4. Initialize Terraform, review its plan, and apply the reviewed changes.

```bash
terraform -chdir=infra init
terraform -chdir=infra plan -out=launchops.tfplan
terraform -chdir=infra apply launchops.tfplan
terraform -chdir=infra output
```

Provisioning incurs AWS charges. Terraform state is local and must be protected. Review instance replacement plans carefully: PostgreSQL storage is on the instance's root volume.

Set these GitHub Actions repository variables from Terraform outputs:

| Repository variable | Terraform output |
|---|---|
| `AWS_REGION` | `region` |
| `AWS_ROLE_ARN` | `github_role_arn` |
| `INSTANCE_ID` | `instance_id` |
| `ARTIFACT_BUCKET` | `artifact_bucket` |
| `ECR_REPOSITORY` | `ecr_repository` |

Before releasing, verify `/var/log/launchops-bootstrap-complete` exists on the host through Session Manager. Then run the **Release** workflow from `main` with `operation=deploy`. The workflow tests the workload, builds/scans/publishes its image, uploads deployment configuration, executes Ansible through SSM, and waits for the remote health result.

## Recovery and observability

- **Application rollback:** the Release workflow's `rollback` operation redeploys the previous successful image. This does not revert database schemas or deployment configuration.
- **Database backup:** scheduled daily by cron; the `backup` workflow operation also exports PostgreSQL to private encrypted S3 storage.
- **Database restore:** select `restore`, supply the backup object key, and confirm `REPLACE-DATABASE`. The script creates a safety backup and restores within a transaction while the API is stopped.
- **Monitoring:** CloudWatch receives a one-minute readiness metric and native EC2 CPU metrics. Alarms publish to SNS; notification delivery requires a confirmed subscription.
- **Logs:** SSM operation output goes to CloudWatch; application/proxy/database logs remain in rotating local Docker logs.

## Deployment constraints

The default deployment uses one EC2 instance, restricted-IP HTTP access, and a shared API key. Configure HTTPS and appropriate identity controls before transmitting personal or confidential data. Container replacement can interrupt service. High availability, database schema migrations, point-in-time recovery, full-configuration rollback, remote Terraform state, and external availability probes are outside the current implementation.

For teardown, retain required backups, stop scheduled operations, empty the project's ECR repository and versioned S3 bucket, review `terraform plan -destroy`, and run `terraform destroy`. Verify resources and subsequent billing in the target account.

## Repository structure

| Path | Responsibility |
|---|---|
| `app/` | API, database model, browser interface |
| `tests/` | Application behavior tests |
| `infra/` | AWS infrastructure and first-boot setup |
| `ansible/` | Host configuration and schedules |
| `scripts/` | Deployment, recovery, and validation |
| `nginx/` | Reverse-proxy configuration |
| `.github/workflows/` | CI and operational workflows |
| `docs/VERIFICATION.md` | Validation evidence and cloud acceptance status |

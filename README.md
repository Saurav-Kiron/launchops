# LaunchOps

**A hands-on DevOps portfolio project: take a small job-application tracker from source code to an AWS deployment.**

[![CI](https://github.com/Saurav-Kiron/launchops/actions/workflows/ci.yml/badge.svg)](https://github.com/Saurav-Kiron/launchops/actions/workflows/ci.yml)

Python · FastAPI · PostgreSQL · Docker · Nginx · GitHub Actions · Terraform · Ansible · AWS

## Start here

Read the **[complete beginner manual](docs/MANUAL.md)**. It explains the ideas, every project file, local commands, AWS setup, release pipeline, backups, recovery, troubleshooting, limitations, and interview exercises.

See **[verification results](docs/VERIFICATION.md)** for the distinction between checked code and a live AWS deployment.

## What it does

- Track job applications through a browser UI and authenticated REST API.
- Run locally with Docker Compose and PostgreSQL.
- Provision a VPC, EC2 host, private S3 bucket, ECR repository, IAM roles, and CloudWatch alarms through Terraform.
- Configure the Linux host with Ansible.
- Test and scan changes in GitHub Actions.
- Deploy commit-tagged images through AWS Systems Manager using short-lived OIDC credentials.
- Check readiness and attempt application rollback on failed deployment.
- Back up PostgreSQL to S3 and restore a selected backup with an explicit confirmation.

```mermaid
flowchart LR
    Developer --> GitHub
    GitHub --> CI[Tests and container smoke test]
    CI --> Review[Manual Release workflow]
    Review --> ECR[Container registry]
    Review --> S3[Private release bundle]
    Review --> SSM[Systems Manager]
    SSM --> EC2[EC2: Ansible and Docker Compose]
    Browser --> Nginx
    subgraph EC2 host
      Nginx --> API[FastAPI]
      API --> DB[(PostgreSQL volume)]
    end
    DB --> Backup[S3 database backups]
    EC2 --> CW[CloudWatch readiness and CPU alarms]
```

## Quick local start

Install Python 3.12+ and Docker Desktop with Linux containers. Start Docker Desktop, open a terminal in this folder, and run:

```powershell
python scripts/init_env.py
docker compose up --build -d --wait
```

Open <http://localhost:8080>. Open `.env` locally and copy its `API_KEY` into the page's access-key box. Never commit or share that file. Use fictional job records.

```powershell
docker compose logs --tail=50
python scripts/smoke.py
docker compose down
```

`down` preserves the database volume. `down -v` deletes it.

## Run development checks

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\python.exe scripts/validate_config.py
terraform -chdir=infra init -backend=false
terraform -chdir=infra validate
```

The manual includes Linux commands and a Docker-free SQLite learning mode.

## AWS deployment

Follow the manual in order. Cloud resources cost money. A GitHub push runs CI; it does **not** automatically provision or deploy AWS resources. Terraform is run by the learner; the Release workflow is started manually after configuration.

This is a **single-host learning environment** with restricted-IP HTTP access. It is not a highly available production service. Add HTTPS, multi-user identity, managed database recovery, migrations, and stronger release guarantees before handling real personal data.

## Repository map

| Folder | Purpose |
|---|---|
| `app/` | API, data model, and browser interface |
| `tests/` | Application behavior checks |
| `infra/` | AWS Terraform configuration |
| `ansible/` | Host configuration |
| `scripts/` | Environment, deployment, operations, validation |
| `nginx/` | HTTP reverse proxy |
| `.github/workflows/` | CI and manual cloud operations |
| `docs/` | Manual and verification record |

Built as a fresher portfolio learning project. Resume claims should reflect the portions you personally run, understand, and can demonstrate.

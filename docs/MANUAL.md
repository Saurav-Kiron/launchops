# LaunchOps: the complete beginner manual

This book explains the repository as though you have never built or deployed an application. You can read it from top to bottom. You do not need to know all the words first.

**Project name:** LaunchOps. **Application:** a job-application tracker. **Learning goal:** understand how code becomes a running service and how to keep that service working.

The code and automation have been written. Creating cloud infrastructure and running a real AWS deployment are separate actions. Read [VERIFICATION.md](VERIFICATION.md) for evidence and remaining cloud checks. Do not confuse a configured backup script with a backup that has actually been restored successfully.

## Contents

1. [The story](#1-the-story)
2. [The toolbox](#2-the-toolbox)
3. [The two journeys](#3-the-two-journeys)
4. [Your first local run](#4-your-first-local-run)
5. [Run without Docker](#5-run-without-docker)
6. [Use the application and API](#6-use-the-application-and-api)
7. [Understand the Python application](#7-understand-the-python-application)
8. [Understand Docker and Nginx](#8-understand-docker-and-nginx)
9. [Every file in the repository](#9-every-file-in-the-repository)
10. [Tests and quality checks](#10-tests-and-quality-checks)
11. [Prepare your AWS account](#11-prepare-your-aws-account)
12. [Create the infrastructure](#12-create-the-infrastructure)
13. [Connect GitHub to AWS](#13-connect-github-to-aws)
14. [First deployment](#14-first-deployment)
15. [How a release works](#15-how-a-release-works)
16. [Rollback and failure recovery](#16-rollback-and-failure-recovery)
17. [Backups and restoration](#17-backups-and-restoration)
18. [Monitoring and daily operation](#18-monitoring-and-daily-operation)
19. [Troubleshooting](#19-troubleshooting)
20. [Security and limitations](#20-security-and-limitations)
21. [Costs and cleanup](#21-costs-and-cleanup)
22. [Practice, interview answers, and resume evidence](#22-practice-interview-answers-and-resume-evidence)
23. [Configuration reference](#23-configuration-reference)
24. [Further reading](#24-further-reading)

## 1. The story

Imagine you have a notebook listing jobs you applied for. Each line says the company, the job, and whether you have an interview. LaunchOps is that notebook inside a website.

Writing the website is only one job. Someone must also answer these questions:

- Where will it run?
- How will a new version get there?
- How do we know it works?
- What if it breaks?
- What if the computer disappears?

DevOps work helps answer these questions with repeatable instructions. Instead of clicking the same buttons every time, we write instructions a computer can follow.

An analogy: the application is a toy. Docker is its travel box. ECR is the shelf holding boxes. EC2 is the playroom. Terraform builds the playroom. Ansible prepares the room. GitHub Actions is the conveyor belt bringing tested boxes to the room. Monitoring is the alarm bell. A backup is a spare notebook stored somewhere else.

The analogy is a starting point. A Docker container is actually a running process with an isolated filesystem and networking. An EC2 instance is a virtual computer rented from AWS.

## 2. The toolbox

| Word or tool | Simple meaning | Its job here |
|---|---|---|
| Terminal | A place where you type commands | Run programs and inspect results |
| Directory | Another word for folder | Organize project files |
| Git | A history notebook for code | Save named snapshots called commits |
| GitHub | An online home for Git repositories | Store code and run automation |
| Repository or repo | A project and its history | The `launchops` project |
| Python | A programming language | Write the API and helper programs |
| FastAPI | A toolkit for web APIs | Receive HTTP requests and send responses |
| HTTP | Rules browsers use to talk to websites | Carry requests such as GET and POST |
| API | A doorway programs can use | Create, list, update, delete applications |
| JSON | A structured text format | Carry API data |
| PostgreSQL | A database | Keep application records |
| SQLite | A small database stored in one file | Learn without a separate database server |
| SQLAlchemy | A Python database toolkit | Translate Python operations into SQL |
| Image | A packaged application recipe and filesystem | A versioned artifact we can run |
| Container | A running instance of an image | Run API, database, or proxy |
| Docker Compose | A description of several containers | Start the three services together |
| Volume | Persistent container storage | Keep PostgreSQL data when containers restart |
| Nginx | A web server and reverse proxy | Forward browser traffic to the API |
| AWS | A cloud provider | Rent infrastructure |
| EC2 | A virtual computer | Run Docker on Linux |
| ECR | A container-image registry | Store our application images |
| S3 | Object storage | Hold release bundles and backup files |
| VPC | A private cloud network | Contain our subnet and server |
| Subnet | A section of a network | Place the EC2 instance |
| Security group | A cloud firewall | Limit incoming connections |
| IAM | AWS permission system | Decide which identity can do what |
| OIDC | A way to prove identity between services | Let GitHub obtain temporary AWS access |
| SSM | AWS Systems Manager | Run commands on EC2 without an SSH port |
| Terraform | Infrastructure instructions | Create AWS resources from code |
| Ansible | Machine-configuration instructions | Configure Docker Compose, credentials, and schedules |
| CI | Continuous integration | Check code changes automatically |
| CD | Continuous delivery/deployment | Prepare or perform releases; ours is manually triggered |
| Trivy | A vulnerability scanner | Block known critical, fixable image vulnerabilities |
| CloudWatch | AWS logs, metrics, and alarms | Observe commands, CPU, and readiness |
| SNS | A notification service | Send alarm notifications after you subscribe |
| Bash | A Linux command language | Run deployment and maintenance scripts |
| YAML | An indented configuration format | Describe workflows, Compose, and Ansible |
| HCL | Terraform's configuration language | Describe cloud resources |
| Environment variable | A named setting given to a program | Pass database address, credentials, or version |
| Secret | Information that grants access | The API key and database password |
| Port | A numbered network doorway | HTTP uses 80, local proxy uses 8080 |
| Health check | A small check that asks “are you working?” | Detect an unavailable service |
| Rollback | Return to an older working application | Recover from a faulty release |
| Restore | Put saved data back | Recover from lost or wrong database contents |

## 3. The two journeys

### A visitor's request

```text
Browser -> Nginx -> FastAPI -> PostgreSQL
Browser <- Nginx <- FastAPI <- PostgreSQL
```

You press Save. The browser sends JSON. Nginx forwards it. FastAPI checks the key and fields. SQLAlchemy saves a database row. The server sends the new record back. The browser refreshes the table.

Only Nginx has a published host port. The API and database communicate on Docker's internal network. A Docker service name such as `db` acts like an address inside that network.

### A developer's change

```text
Edit -> commit -> push -> CI checks
                         |
                 manually run Release
                         |
              test -> build -> scan -> ECR
                         |
                  S3 bundle -> SSM
                         |
                Ansible -> Docker -> health check
```

Terraform setup happens before the first cloud release. GitHub does not create your infrastructure on every push.

## 4. Your first local run

### 4.1 Install the tools

On Windows, install Git, Python 3.12 or newer, and Docker Desktop. Docker Desktop needs its supported Windows/WSL2 configuration and hardware virtualization. Start Docker Desktop and choose Linux containers. Linux users can install Docker Engine and the Compose v2 plugin instead.

Use official installation pages linked at the end of this manual. Check that installation worked:

```powershell
git --version
python --version
docker --version
docker compose version
docker info
```

`docker info` must contact the running engine. A version number alone does not mean the engine has started.

### 4.2 Get the code

If you already have this project folder, open a terminal there. Otherwise:

```powershell
git clone https://github.com/Saurav-Kiron/launchops.git
cd launchops
```

`clone` downloads the code and history. `cd` changes the current folder. All later commands assume the current folder is `launchops`, unless they say otherwise.

### 4.3 Make your private settings

```powershell
python scripts/init_env.py
```

The script makes `.env`, containing a random database password and API key. It uses hexadecimal characters so the generated password can safely appear in the database URL. It refuses to overwrite an existing file, preventing accidental password changes.

Open `.env` in your editor. Keep the API key private. Do not paste its contents in GitHub, screenshots, or a public issue. `.gitignore` prevents normal Git staging of this file; it cannot protect you if you force-add or copy secrets elsewhere.

### 4.4 Start everything

```powershell
docker compose up --build -d --wait
```

`up` creates and starts services. `--build` builds the application image. `-d` runs in the background. `--wait` waits for running/healthy services.

The first run downloads images and Python packages. Later runs reuse cached layers. Open <http://localhost:8080>. Enter the API key from `.env`, add a fictional company, and press Save.

### 4.5 Check and stop

```powershell
docker compose ps
docker compose logs --tail=50
python scripts/smoke.py
docker compose down
```

`ps` lists services. `logs` shows their messages. The smoke test creates, reads, updates, and removes one test record through Nginx and PostgreSQL. `down` stops the services and removes their containers and default network. Your `pgdata` volume remains.

Start again with `docker compose up -d --wait`. Your records should still exist.

**Data-deleting command:** `docker compose down -v` also deletes the database volume. Use it only when you deliberately want to erase this local lab's records.

## 5. Run without Docker

This mode helps you understand the Python application before using containers. It uses SQLite and skips Nginx, PostgreSQL, and cloud infrastructure. It is not proof that the container deployment works.

In PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
$env:API_KEY = .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(24))"
$env:DATABASE_URL = 'sqlite:///./launchops.db'
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Leave that terminal open. In another PowerShell terminal, open your browser at <http://localhost:8000>. The key exists in the first terminal's environment; you can inspect `$env:API_KEY` there before starting the server. Do not publish it.

In Linux or WSL:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
export API_KEY="$(.venv/bin/python -c 'import secrets; print(secrets.token_hex(24))')"
export DATABASE_URL=sqlite:///./launchops.db
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Press Ctrl+C to stop the development server. SQLite data remains in `launchops.db`. Installing a virtual environment keeps this project's packages separate from other Python projects. Calling its Python executable directly avoids PowerShell activation-policy problems.

## 6. Use the application and API

The browser interface lets you add a company and role, change status, and delete a record. Status must be exactly `Applied`, `Interview`, `Offer`, or `Rejected`. The page shows the newest 100 records. The API allows up to 200 records per request and supports an offset.

The key is held in the page's password field and sent in an `X-API-Key` header. It is not saved to local storage. Reloading the page clears it. This is a shared-key lab, not a multi-user login system.

| Method | Path | Key needed? | Result |
|---|---|---|---|
| GET | `/` | No | Browser interface |
| GET | `/docs` | No | Interactive API documentation |
| GET | `/openapi.json` | No | Machine-readable API description |
| GET | `/health/live` | No | Process alive and application version |
| GET | `/health/ready` | No | Database connection works; otherwise 503 |
| GET | `/api/applications?limit=100&offset=0` | Yes | Newest records first |
| POST | `/api/applications` | Yes | Create a record; HTTP 201 |
| PUT | `/api/applications/{id}` | Yes | Replace company, role, and status |
| DELETE | `/api/applications/{id}` | Yes | Remove a record; HTTP 204 |

Open `/docs`, choose Authorize, enter the key, and try requests. PUT requires the full company/role payload; it is not a partial PATCH operation. Omitting status resets it to its default, `Applied`.

Example JSON:

```json
{"company":"Example Company","role":"DevOps Intern","status":"Applied"}
```

Example PowerShell for Docker mode:

```powershell
$headers = @{ 'X-API-Key' = 'PASTE-YOUR-LOCAL-KEY-HERE' }
$body = @{ company = 'Example Company'; role = 'DevOps Intern'; status = 'Applied' } | ConvertTo-Json
Invoke-RestMethod -Uri http://localhost:8080/api/applications -Method Post -Headers $headers -ContentType application/json -Body $body
Invoke-RestMethod -Uri http://localhost:8080/api/applications -Headers $headers
```

An ID is a record's number. `created_at` is the creation time. PostgreSQL stores a timezone-aware timestamp; SQLite may return timestamps without the offset. We create times using UTC.

Common HTTP response numbers: 200 success, 201 created, 204 deleted with no body, 401 missing/wrong key, 404 missing record, 422 invalid fields, 503 database not ready. A failed database write may return a generic server error; inspect server logs for its cause.

## 7. Understand the Python application

Read `app/main.py` from top to bottom:

1. Imports bring in tools written elsewhere.
2. Environment settings choose the database, API key, and release version.
3. The engine manages database connections. `pool_pre_ping=True` checks pooled connections before reuse.
4. `Base` is the parent of database models.
5. `Application` describes the table: integer ID, company, role, status, and creation time.
6. `ApplicationInput` checks incoming JSON. It strips surrounding whitespace, rejects empty or oversized strings, restricts statuses, and rejects unknown fields.
7. `ApplicationOutput` describes the JSON returned to callers, including ID and timestamp.
8. `session()` gives each request a database session and closes it afterward. Uncommitted failed work is rolled back when the session closes.
9. `authorize()` compares the supplied header to the configured key with a timing-resistant comparison.
10. The lifespan function runs during startup. It refuses a missing/short key and creates tables that do not exist. During shutdown it closes the engine.
11. Route functions handle each HTTP path. `Depends` asks FastAPI to supply a session or check authorization.

`database.add()` schedules an insertion. `commit()` saves it. `refresh()` reads generated fields such as the ID. Listing uses SQLAlchemy's query builder rather than assembling user-controlled SQL strings.

The database is initialized at startup with `create_all`. This creates missing tables but **does not migrate existing schemas**. A future schema change needs a migration tool such as Alembic. The rollback script cannot undo database schema changes.

The HTML file contains CSS for appearance and JavaScript for browser behavior. `fetch()` sends requests; `textContent` displays user-supplied text without treating it as HTML. The UI intentionally has no build step or JavaScript dependency chain.

## 8. Understand Docker and Nginx

### Dockerfile, step by step

- `FROM python:3.12-slim` chooses a small Linux image containing Python.
- `ENV` prevents bytecode files and makes logs appear promptly.
- `WORKDIR /app` chooses the working folder inside the image.
- Copying `requirements.txt` before application code lets Docker reuse dependency installation when only code changes.
- `pip install` installs runtime packages. Tests and Terraform are not part of this image.
- `useradd` creates an unprivileged application user, ID 10001.
- Application files are copied with that user's ownership.
- `USER` makes the application run without root privileges.
- `EXPOSE` documents port 8000; it does not publish it to your computer.
- `HEALTHCHECK` calls readiness with Python's HTTP library.
- `CMD` launches Uvicorn, the process serving FastAPI.

### Compose, service by service

`db` uses PostgreSQL 16 and a named `pgdata` volume. `pg_isready` reports whether PostgreSQL accepts connections. No database port is published to the host.

`app` receives the PostgreSQL URL and API key. It waits for database health before starting. The root filesystem is read-only, `/tmp` is temporary writable storage, Linux capabilities are removed, and privilege escalation is disabled.

`proxy` uses Nginx and mounts its configuration read-only. It waits for application health. Locally, it listens only on `127.0.0.1:8080`. In AWS, Ansible changes that to host port 80 on all interfaces; the AWS security group still restricts who can connect.

All services restart unless deliberately stopped. Their JSON logs rotate at 10 MB, keeping three files per service. This prevents unlimited container-log growth; database data and images still need disk monitoring.

### Why Nginx needs a resolver

Docker can give a recreated API container a different internal IP. Nginx uses Docker's DNS address `127.0.0.11` and a variable backend so it re-resolves the `app` name. A fixed startup lookup can otherwise leave a proxy pointing at an old address after release.

Nginx sets a 16 KB request-body limit, a basic per-IP request rate, timeouts, and several response headers. This reduces accidental overload but is not a full security gateway. The image tags for base Python, PostgreSQL, and Nginx select maintained image families rather than fixed digests; rebuilding can pick up patched images. Pin image digests for stricter reproducibility.

## 9. Every file in the repository

| File | What to understand |
|---|---|
| `README.md` | The front door: purpose, quick start, architecture, and links |
| `.gitignore` | Keeps secrets, local databases, tools, environments, and Terraform state out of Git |
| `.gitattributes` | Ensures shell scripts and YAML use Linux-compatible line endings |
| `.dockerignore` | Keeps local secrets and unrelated files out of Docker's build context |
| `requirements.txt` | Direct runtime dependencies and selected versions |
| `requirements-dev.txt` | Runtime packages plus test, lint, YAML, and Terraform-parsing tools |
| `pyproject.toml` | pytest discovery and Ruff lint settings |
| `Dockerfile` | Builds the application container |
| `compose.yaml` | Defines API, PostgreSQL, proxy, persistent volume, health, and logging |
| `app/__init__.py` | Marks the app as a Python package |
| `app/main.py` | Database model, input rules, key checks, health checks, API routes |
| `app/static/index.html` | Browser interface, CSS, and JavaScript |
| `nginx/default.conf` | Proxy routing, DNS refresh, limits, and headers |
| `tests/conftest.py` | Temporary SQLite test database, test client, and test-only key |
| `tests/test_app.py` | Authentication, CRUD, input checks, pagination, health, and DB-failure tests |
| `scripts/init_env.py` | Generates private credentials once |
| `scripts/common.sh` | Shared strict Bash settings, project path, Compose helper, environment loader |
| `scripts/deploy.sh` | Image validation, ECR login, pull, start, health check, previous-image recovery |
| `scripts/rollback.sh` | Redeploys `.previous-image` using the same deployment logic |
| `scripts/backup.sh` | Locks operations, dumps database, uploads encrypted S3 object |
| `scripts/restore.sh` | Checks confirmation and file, makes a safety copy, restores transactionally |
| `scripts/cloud_release.py` | Sends an SSM command, polls status, prints results, fails on remote failure |
| `scripts/smoke.py` | Exercises real HTTP CRUD through the running proxy |
| `scripts/validate_config.py` | Parses YAML and HCL syntax; does not prove AWS correctness |
| `ansible/playbook.yml` | Starts Docker, installs Compose, sets credentials/config, schedules backup and health |
| `infra/versions.tf` | Terraform version bounds, AWS provider, region, default tags |
| `infra/variables.tf` | User-supplied network, repository, region, and instance settings |
| `infra/main.tf` | AWS resource definitions and IAM policies |
| `infra/outputs.tf` | Values needed for GitHub and browser access |
| `infra/user_data.sh.tftpl` | First-boot Linux setup rendered by Terraform |
| `infra/terraform.tfvars.example` | Safe example settings; copy and customize |
| `infra/.terraform.lock.hcl` | Provider selection and checksums; commit it |
| `.github/workflows/ci.yml` | Tests, infrastructure validation, container smoke test, scan |
| `.github/workflows/release.yml` | Manual deployment, rollback, backup, or restore |
| `docs/MANUAL.md` | This manual |
| `docs/VERIFICATION.md` | What was tested, with evidence and limits |

Generated files are also important: `.env` stores credentials; `.current-image` and `.previous-image` store release pointers; `terraform.tfstate` maps Terraform resources to AWS IDs; `.terraform/` holds downloaded providers; `.venv/` holds Python packages; `.tools/` may hold temporary local tools. They do not belong in Git. A later Python lock file, if present, records resolved package versions for that environment.

## 10. Tests and quality checks

Run from the project root in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\python.exe scripts/validate_config.py
terraform -chdir=infra fmt -check
terraform -chdir=infra init -backend=false
terraform -chdir=infra validate
```

If `.venv` does not exist, create it and install `requirements-dev.txt` first. On Linux use `.venv/bin/python`, `.venv/bin/ruff`, and the same Terraform commands.

The application tests use temporary SQLite, not your real database. They test six scenarios: home/health, authentication, full CRUD with pagination and missing IDs, invalid inputs, a simulated database failure, and persistence across requests. The key in those tests is deliberately fake.

CI has three independent jobs:

1. **test:** Python tests, Ruff, Bash syntax, YAML/HCL parsing.
2. **terraform:** formatting, provider initialization, provider-aware validation. No AWS credentials or `apply` are used.
3. **container:** PostgreSQL + API + Nginx startup, real HTTP smoke test, Trivy scan, logs, cleanup.

Trivy fails the job for known CRITICAL vulnerabilities with an available fix. `--ignore-unfixed` means unfixed issues do not block this check; it does not mean the image has no vulnerabilities. HIGH issues do not block the current rule. A scanner failure due to download or registry access is not a clean scan. Read the output.

A passed unit test does not prove backup recovery, AWS networking, IAM permissions, or a live release. Keep those checks separate in your evidence notebook.

## 11. Prepare your AWS account

Do this after local Docker works. You need an AWS account, an authorized IAM identity, AWS CLI v2, and Terraform 1.9 or newer below 2.0. The workflow uses Terraform 1.9.8 for validation. The default region is Mumbai, `ap-south-1`.

Prefer an AWS IAM Identity Center/SSO login if your account supports it:

```powershell
aws configure sso
aws sso login --profile YOUR-PROFILE
$env:AWS_PROFILE = 'YOUR-PROFILE'
aws sts get-caller-identity
```

This last command should show the intended account and identity. Do not use root access keys. Configure a budget alert in AWS Billing before provisioning. Account permission setup differs between personal and organization accounts; your setup identity must be allowed to create the resources defined in `infra/main.tf`, including IAM roles and policies, EC2 networking, S3, ECR, SSM reads, CloudWatch, and SNS. The GitHub role intentionally cannot create infrastructure.

The design uses one public-subnet instance, without a NAT gateway or load balancer. EC2 has a public address for outbound downloads and restricted-IP HTTP access. No inbound port 22 is configured.

**This lab uses HTTP.** A restricted firewall does not encrypt traffic. Use fictional records and a disposable lab key. Add HTTPS before real personal data or wider access.

## 12. Create the infrastructure

### 12.1 Make configuration

```powershell
Copy-Item infra/terraform.tfvars.example infra/terraform.tfvars
```

Edit the copied file. Set `allowed_cidr` to your current public IPv4 followed by `/32`. Find it through your router/network information or a trusted public-IP checker. `203.0.113.10` is a documentation address and will not let you connect. Your local Wi-Fi address such as `192.168.x.x` is not the public address AWS sees.

Keep `github_repository` exactly equal to the owner/repository name including case. If your AWS account already has a GitHub OIDC provider, set `existing_oidc_provider_arn` to its ARN. AWS permits one provider for a given URL per account; trying to create a second will fail.

The instance defaults to `t3.small`, x86-64, with an encrypted 16 GB gp3 root volume. The playbook downloads an x86-64 Compose binary. Do not switch to ARM types such as `t4g` without changing the AMI and binary architecture too.

### 12.2 Preview, then apply

```powershell
terraform -chdir=infra init
terraform -chdir=infra fmt -check
terraform -chdir=infra validate
terraform -chdir=infra plan -out=launchops.tfplan
terraform -chdir=infra apply launchops.tfplan
terraform -chdir=infra output
```

`init` downloads providers. `plan` previews additions, changes, and deletions. Review it before `apply`. Applying a saved plan performs it without another interactive confirmation; creating/reviewing the plan is your decision point.

State is stored locally in `infra/terraform.tfstate`. Keep it safe and private. Losing it makes management and cleanup harder. This single-learner lab does not include shared remote state locking. A team should use a dedicated secure remote backend and locking before collaborating.

### 12.3 Resources you have just requested

- A VPC, public subnet, internet gateway, route table, and route association.
- A security group allowing only port 80 from your configured CIDR, plus outbound traffic.
- An ECR repository with immutable tags and scanning enabled.
- A private, encrypted, versioned S3 bucket named `launchops-ACCOUNT-REGION`.
- An EC2 host role and instance profile; the SSM managed-node policy.
- A GitHub OIDC provider, unless reusing an existing one, and a main-branch-limited GitHub role.
- The EC2 instance with IMDSv2 required and encrypted root storage.
- A seven-day SSM CloudWatch log group, readiness/CPU alarms, and an SNS topic.

The S3 lifecycle expires current objects after 30 days and noncurrent versions after seven days. Delete markers and versioning can make cleanup less obvious. ECR images have no automatic retention policy so previous releases remain available; clean them deliberately after you no longer need rollback.

Resource names assume one LaunchOps installation per AWS account/region. Some IAM names are account-wide. This is not a multi-environment Terraform module.

### 12.4 Wait for first-boot setup

Terraform completion does not mean the operating system finished installing packages. In AWS Console, open Systems Manager, choose the instance in managed nodes/Fleet Manager, and open a Session Manager session. The exact menu wording can vary.

Run on the host:

```bash
sudo tail -n 80 /var/log/cloud-init-output.log
sudo test -f /var/log/launchops-bootstrap-complete && echo READY
sudo docker --version
sudo /opt/launchops-tools/bin/ansible-playbook --version
```

The completion marker must exist. Bootstrap installs Docker, Python 3.11, a separate Ansible environment, and cron, and enables the SSM agent. It writes the region and S3 bucket into root-controlled files. It does not yet start the application.

If the instance does not appear in Systems Manager, check the instance role, SSM agent, outbound network, route table, and public IPv4 assignment. Do not solve it by opening SSH to everyone.

## 13. Connect GitHub to AWS

Open your repo on GitHub. Go to Settings -> Secrets and variables -> Actions -> Variables. Add these repository variables using `terraform output`:

| GitHub variable | Terraform output |
|---|---|
| `AWS_REGION` | `region` |
| `AWS_ROLE_ARN` | `github_role_arn` |
| `INSTANCE_ID` | `instance_id` |
| `ARTIFACT_BUCKET` | `artifact_bucket` |
| `ECR_REPOSITORY` | `ecr_repository` |

Do not include the quotation marks Terraform displays. These are identifiers, not secret access keys. Do not add the application API key or database password to GitHub.

An optional CLI example for one variable:

```powershell
gh variable set AWS_REGION --body ap-south-1 --repo Saurav-Kiron/launchops
```

OIDC works like a temporary visitor badge. GitHub proves the workflow belongs to this exact repo's `main` branch. AWS grants short-lived credentials for the configured role. No long-lived AWS access key is stored in the repository.

The role can push only to this ECR repository, upload only release objects in this S3 bucket, and send the chosen SSM document only to this instance. ECR authorization and SSM command-status APIs require broader resource scope. SSM shell access is still powerful: anyone who can change and run trusted main-branch workflows can operate this host. Protect `main`, review changes, and keep repository write access limited.

Do not casually change the workflow to a GitHub Environment without also changing the IAM trust subject. Environment-based OIDC subjects have a different format from branch subjects.

## 14. First deployment

1. Confirm local Docker and GitHub CI are green.
2. Confirm Terraform outputs and all five GitHub variables are set.
3. Confirm the first-boot marker exists on EC2.
4. Open GitHub -> Actions -> Release -> Run workflow.
5. Choose branch `main` and operation `deploy`.
6. Watch each step. A failed step is a reason to inspect logs, not assume deployment finished.
7. On success, open the `app_url` from Terraform while using the public IP allowed by the firewall.

The first deployment creates `/opt/launchops/.env` on the host. To retrieve its key, use a private Session Manager session:

```bash
sudo cat /opt/launchops/.env
```

Read it privately; do not capture it in shared screenshots or public CI logs. Enter only its `API_KEY` value in the tracker page. The local and AWS keys are different.

The custom readiness alarm can be in ALARM before the first successful deployment because missing metrics count as failure. That is expected until the host starts reporting readiness.

No AWS deployment was performed merely by publishing this repository. Follow these steps in your own account to produce a live deployment and record its evidence.

## 15. How a release works

The Release workflow is manual and allowed only on `main`. A concurrency group prevents two cloud workflows from running together.

1. Checkout gets the selected commit's files.
2. Configuration checks reject missing AWS variables.
3. Python tests, lint, and configuration parsing run again.
4. For deploys, a temporary Docker Compose stack runs the PostgreSQL smoke test, then is removed.
5. The AWS credentials action exchanges GitHub's identity for temporary AWS credentials.
6. Docker builds the application and tags it with the full 40-character commit SHA.
7. Trivy checks the image before it is published.
8. ECR receives the image, unless that immutable commit tag already exists. A rerun reuses the existing image; its original image can differ from a newly rebuilt base image. Create a new commit to release a newly rebuilt image under a new tag.
9. A tar archive containing Compose, Nginx, Ansible, and scripts is uploaded to `releases/COMMIT.tar.gz` in S3.
10. `cloud_release.py` sends an `AWS-RunShellScript` SSM command to the specific instance.
11. The host downloads and extracts the bundle into `/opt/launchops`.
12. Ansible configures the host idempotently: repeated runs keep existing credentials and desired settings.
13. `deploy.sh` locks operations, validates the ECR image name, logs Docker into ECR using the instance role, and pulls images.
14. Compose starts the application and waits for its health check.
15. A request through local Nginx checks end-to-end readiness.
16. Success updates `.current-image` and `.previous-image`. Failure attempts to restart the previous application image and marks the workflow failed.
17. Python polls SSM until a terminal result or timeout and prints the remote output. Returning a command ID alone does not count as success.

`set -Eeuo pipefail` makes Bash stop on many errors, unset variables, and failed pipelines. `flock` is a host-side lock shared by deployment, backup, and restore. It prevents two cooperating scripts from changing the application/database at once. A backup may skip its run if a release holds the lock; look at cron logs and retry. The SSM bundle extraction and playbook occur before that host lock, so do not manually run simultaneous release commands outside the serialized GitHub workflow.

The deployment briefly replaces containers; it is not zero downtime. The image is immutable by tag, but the release bundle is not cryptographically signed and can be overwritten by an authorized role. Production systems should use stronger artifact integrity and complete release-directory switching.

## 16. Rollback and failure recovery

After two successful different deploys, `.current-image` points to the latest image and `.previous-image` to the prior one. The first deployment has no previous release.

To request rollback, run the Release workflow with `operation=rollback`. It reads `.previous-image` and feeds it into `deploy.sh`. You can also run on the EC2 host:

```bash
sudo bash /opt/launchops/scripts/rollback.sh
```

A successful rollback makes the previously current image the next rollback target, allowing a deliberate return. Redeploying the same commit twice can make both pointers identical; retain your earlier commit tags and use `deploy.sh FULL-ECR-IMAGE:COMMIT` privately on the host if you need a specific older version.

Automatic recovery covers a new image that fails Compose startup/readiness or the final proxy check. Pull failures occur before replacement and leave the existing containers in place. If no old successful image exists, failed first deployment requires investigation.

**Boundary:** rollback switches application images. It does not restore old Compose/Nginx/Ansible files, host settings, database data, or schemas. Changes to those files can require reverting Git and deploying that commit, plus explicit configuration repair. A complete production release system should version and switch the entire deployment configuration too.

Practice on disposable data: make a healthy second release, then temporarily modify the readiness endpoint to return 503, commit, and deploy. The failing release should be marked failed and the old image should be attempted. Revert your experimental change afterward. Never present this test as performed unless you actually run it and inspect the result.

## 17. Backups and restoration

### What is backed up?

`pg_dump -Fc` exports a transactionally consistent logical PostgreSQL database into a custom-format file. The dump is uploaded to S3 with AES256 server-side encryption. Its object key resembles `backups/20261201T120000Z.dump`. The bucket is private, encrypted, versioned, and blocks unencrypted transport.

The dump does not contain the host's `.env`, Docker images, Linux configuration, or Terraform state. Those need separate secure recovery plans. In particular, losing the host also loses the generated API key and password; generating new credentials on a replacement host is possible, but recovery is manual.

### Scheduled and manual backups

Ansible installs `/etc/cron.d/launchops-backup`, running daily at 02:17 in the host's timezone. Check `date` on the host; do not assume this is India time. The script removes its temporary local dump on exit. It reports success only after upload succeeds.

Run Release with operation `backup`, or on the host:

```bash
sudo bash /opt/launchops/scripts/backup.sh
sudo tail -n 50 /var/log/launchops-backup.log
```

Use the S3 console with your authorized operator identity to locate the object. The host role has object-level backup access but no bucket listing permission. A successful upload is not proof of recoverability; test restoration.

### Restore a chosen backup

Restoring replaces database objects/data. First record the current application rows and choose a specific backup. In the Release workflow select `restore`, fill `backup_key` with the exact key, and type `REPLACE-DATABASE` in the confirmation field.

Host equivalent:

```bash
sudo bash /opt/launchops/scripts/restore.sh backups/20261201T120000Z.dump REPLACE-DATABASE
```

The script validates the key pattern, locks operations, downloads the dump, checks its archive listing, and makes a fresh safety backup to S3 before changing anything. It stops the API, restores with `--clean --if-exists --single-transaction --exit-on-error`, and starts the application again. A restore error leaves the API stopped so partially restored service is not exposed. With the single transaction, database changes roll back on a restore error. Inspect the logs before restarting manually.

Only restore dumps generated by this trusted project. A database archive can contain SQL commands. Object access controls matter.

### A real restore drill

1. Create record A in the UI.
2. Make a backup and write down its exact key.
3. Create record B.
4. Restore the chosen backup.
5. Verify A exists and B does not.
6. Record start/end time and any errors.

The maximum nominal data loss with one daily backup is around a day, and potentially longer if jobs fail or are skipped. No recovery-time guarantee has been measured. The volume sits on the EC2 root disk and can be lost with instance replacement. S3 backups reduce this risk but do not automate replacement-host recovery.

## 18. Monitoring and daily operation

### What the project observes

- Application container health: readiness endpoint every 15 seconds, with a startup allowance.
- PostgreSQL health: `pg_isready` every five seconds.
- Custom `LaunchOps/Ready` metric: cron checks the local Nginx readiness URL every minute and submits 1 for ready, 0 for failure.
- Readiness alarm: minimum below 1 for two one-minute periods, with missing data treated as failure.
- EC2 CPU alarm: average above 80% for two five-minute periods.
- SSM deployment/operation output: `/launchops/ssm` CloudWatch log group, seven-day retention.
- Container application/proxy/database logs: local Docker JSON logs with rotation.
- Backup/health cron output: local files under `/var/log`.

The API's normal request logs are local Docker logs; this project does not ship every application log to CloudWatch. There is no Grafana dashboard in Project 1. Host disk/memory metrics, external HTTP checks, backup-age alarms, and log rotation for the cron log files are useful next improvements.

Alarms publish to an SNS topic. You must subscribe a destination such as your email in the SNS console and confirm the subscription before emails arrive. The topic existing by itself does not notify your inbox. Use the `alert_topic_arn` Terraform output to find it.

### Host inspection commands

In a private Session Manager session:

```bash
sudo -i
cd /opt/launchops
docker compose ps
docker compose logs --tail=80 app
docker compose logs --tail=80 db
docker compose logs --tail=80 proxy
curl -fsS http://127.0.0.1/health/ready
df -h
docker system df
cat .current-image
cat .previous-image
tail -n 30 /var/log/launchops-backup.log
tail -n 30 /var/log/launchops-health.log
```

Docker Compose commands that recreate services need the current image/version exported, because release pointers are not automatically imported into your shell:

```bash
export APP_IMAGE="$(cat .current-image)"
export APP_VERSION="${APP_IMAGE##*:}"
docker compose up -d --no-build --wait
```

Use the supplied deployment scripts for releases instead of manually recreating services. Never run broad Docker pruning with volumes unless you understand what data it removes.

## 19. Troubleshooting

| Symptom | Likely cause | What to inspect/do |
|---|---|---|
| `python` not found | Missing install or PATH | Install Python, reopen terminal, try `py --version` |
| Docker cannot connect | Desktop/engine stopped | Start Docker Desktop; run `docker info` |
| Port 8080 busy | Another program uses it | Stop that program or set `HTTP_PORT=8081` in `.env`; update smoke test URL if testing another port |
| `.env already exists` | Credentials were generated earlier | Keep it; this is protection against overwriting |
| API exits at startup | Missing/short key or DB connection failure | Read `docker compose logs app`; confirm `.env` and DB health |
| 401 | Missing/wrong API key | Use the correct environment's API key, without extra spaces |
| 422 | Invalid fields or status | Match the allowed statuses and field lengths |
| Browser load fails in AWS | Wrong public IP restriction, boot incomplete, app not deployed | Check security group, current network public IP, EC2 status, host curl |
| 502 from Nginx | API unavailable | Check API container health, logs, and database |
| PostgreSQL auth failure after editing password | Existing volume has the original password | Restore the original `.env` password or deliberately rotate inside PostgreSQL; changing only Compose does not rotate DB credentials |
| Terraform OIDC duplicate | Provider already exists in account | Configure `existing_oidc_provider_arn`; inspect state before retrying |
| Terraform resource name exists | A prior lab created it | Identify/import or remove only the intended resource; do not blindly delete unrelated infrastructure |
| AWS AccessDenied in workflow | Role trust, region/account, branch, repo, or policy mismatch | Compare exact GitHub variables and IAM trust; inspect denied API |
| SSM node offline | Agent, instance role, outbound route, DNS, or boot problem | Check SSM agent and instance/network setup |
| Release fails before Ansible | First boot not complete | Look for bootstrap-complete marker and cloud-init errors |
| Compose download fails | Network, release URL, or checksum error | Inspect Ansible task output; retry after verifying source |
| Trivy fails | Vulnerability found or scanner download failure | Read the actual reason; patch/rebuild rather than disabling checks |
| Rollback says no previous release | Only one successful release | Deploy another known-good version first |
| Backup job says operation running | Deployment/restore owns lock | Wait for operation completion and rerun backup |
| Restore fails | Wrong key, access denied, corrupt dump, PostgreSQL mismatch | Read remote logs; keep API stopped until data is verified |
| SNS sends nothing | No confirmed subscription | Subscribe and confirm in SNS |
| Readiness alarm immediately fires | Missing metric before first deployment | Complete deployment and inspect cron/CloudWatch metric |
| Disk fills | Images, DB growth, or logs | Check `df -h`, `docker system df`; preserve rollback images and data before cleanup |

Debug from the inside outward: database -> API -> proxy -> host firewall -> cloud firewall -> browser. Change one thing at a time and write down what changed.

## 20. Security and limitations

The project includes useful safeguards: random credentials, no committed `.env`, API authentication, validation, non-root API container, read-only API filesystem, private database networking, restricted HTTP CIDR, IMDSv2, encrypted root volume, private encrypted S3, TLS-only S3 policy, limited AWS roles, short-lived GitHub credentials, immutable ECR tags, and a vulnerability gate.

These do not make it production-ready:

- HTTP does not encrypt the API key. Use fictional data and add HTTPS before real use.
- There is one shared API key, with no user accounts, role separation, or per-user data ownership.
- The API key's startup rule only checks length; generated keys are random, but a manually chosen long predictable key can still be weak.
- One EC2 host and one local database have no high availability. Restart policies recover from some process failures, not host/disk loss.
- Database backups are daily logical dumps, not continuous point-in-time recovery.
- No schema migrations or automatic database rollback are included.
- Rollback covers application images, not an entire release configuration.
- Terraform state is local. Changes to AMI/user data may replace the instance and delete its root-volume data; review replacement plans and back up first.
- Direct Python dependencies are pinned; transitive dependencies may resolve differently unless using a full lock. Container base-image family tags can also move.
- GitHub actions use explicit release-version tags rather than immutable action commit SHAs. Pin verified SHAs and review update automation for stronger supply-chain controls.
- Host bootstrap and package downloads depend on external repositories and internet connectivity.
- SSM command permission is effectively powerful host access. Protect repository writers and the main branch.
- ECR's immutable tags prevent overwriting a tag, but authorized administrators can delete images. Preserve images you need for recovery.
- Monitoring lacks external probes, backup-freshness alerts, disk alarms, and centralized API logs.

To rotate the API key, privately replace only `API_KEY` in the host `.env` with a new random value and recreate the API through the documented deployment flow. Do not randomly change `POSTGRES_PASSWORD`: an initialized PostgreSQL volume retains its original password until you change it inside the database.

## 21. Costs and cleanup

You may pay for EC2 uptime, EBS storage, public IPv4, S3 storage/requests, ECR storage/scans as applicable, CloudWatch metrics/alarms/logs, SNS usage, and network transfer. Free-tier eligibility varies; this project does not assume it is free. Check current AWS pricing for your region before provisioning.

Stopping EC2 does not remove storage, registry images, backups, or every charge. Terraform destroy does not automatically empty non-empty S3/ECR resources in this configuration, which helps avoid accidental data deletion.

Cleanup sequence:

1. Make/download any backup you intentionally want to retain in a secure place.
2. Confirm the AWS account, region, and resource names.
3. Stop running Release operations. Disable the host backup/health cron jobs or stop the instance so it cannot upload new files during cleanup.
4. In ECR, delete only LaunchOps images when you no longer need rollback.
5. In the LaunchOps S3 bucket, delete objects **and all versions and delete markers** after retaining what you need. A versioned bucket may look empty while older versions still exist.
6. Preview `terraform -chdir=infra plan -destroy`.
7. Run `terraform -chdir=infra destroy` and review the confirmation carefully.
8. Verify the named resources are gone in AWS Console and check Billing later for delayed reporting.
9. Remove obsolete GitHub repository variables.

The state file is needed to destroy managed resources. Do not delete it first. A reused existing OIDC provider is not managed/removed by this project; a provider newly created by this project will be removed by destroy, so do not let unrelated roles depend on it without moving ownership appropriately.

Local cleanup is separate: `docker compose down` preserves data; `docker compose down -v` erases this Compose project's local database volume. Neither command removes AWS resources.

## 22. Practice, interview answers, and resume evidence

### A suggested learning order

1. Use the SQLite application and API docs.
2. Read the input model and CRUD routes.
3. Run Docker and explain the three services.
4. Run tests and deliberately break one input rule.
5. Make a small UI change, commit, push, and inspect CI.
6. Read the Terraform plan and explain every resource category.
7. Deploy to AWS and trace a browser request.
8. Make two releases and practice rollback.
9. Perform the A/B backup-restore drill.
10. Trigger a lab readiness failure and observe the alarm; restore service afterward.
11. Destroy the lab and verify cleanup.

### Git commands for later changes

```powershell
git status
git switch -c improve-readme
git add README.md
git commit -m "Explain local setup more clearly"
git push -u origin improve-readme
```

Open a pull request, inspect CI, and merge after review. Do not force-push over history you have not inspected. Protect `main` and require CI checks if your repository plan/settings support it.

### Questions you should be able to answer

**Why Terraform and Ansible?** Terraform creates cloud resources; Ansible configures the operating system. Their responsibilities differ.

**Why Docker?** It packages the API and dependencies consistently. It does not automatically solve secrets, persistence, security, or networking.

**Why separate liveness and readiness?** A process can be alive while unable to reach its database. Traffic should depend on readiness.

**Why OIDC?** It replaces saved long-lived cloud keys with temporary credentials tied to a trusted workflow identity.

**Why use a commit SHA as a tag?** It connects a deployed image to a specific code snapshot. ECR immutable tags prevent silently replacing that snapshot's tag.

**Why a volume and an S3 backup?** A volume survives container recreation. A backup stored outside the host helps recover from host/data loss.

**Is this zero downtime?** No. Single-host Compose replacement can interrupt service. Blue/green or rolling multi-instance deployment is a possible improvement.

**What is the most important limitation?** There are several: HTTP with a shared key, single-host database, image-only rollback, and unmeasured cloud recovery. Explain the one relevant to the interview question.

### Evidence notebook

Keep a private table: date, commit, CI run URL, image tag, operation, start time, end time, outcome, and lesson. Record deployment duration, restore duration, records before/after restore, and alarm behavior. Mask secrets/account details in public screenshots. Add non-sensitive evidence to a future `docs/evidence/` folder.

Possible resume bullets after you personally complete the relevant work:

- Containerized a FastAPI/PostgreSQL application with Docker Compose and Nginx, adding readiness checks and authenticated CRUD endpoints.
- Provisioned an AWS deployment environment with Terraform and configured host operations with Ansible and Systems Manager.
- Implemented GitHub Actions testing, image scanning, commit-tagged ECR releases, and application rollback.
- Automated PostgreSQL backups to private S3 storage and validated recovery through a documented restore drill.

Only use the last two cloud-operation claims after running and checking them. Add numbers only when measured. This is a personal project, not employment or production-company experience.

## 23. Configuration reference

### Runtime `.env`

| Setting | Local/default meaning | Cloud behavior |
|---|---|---|
| `POSTGRES_PASSWORD` | Generated hex password | Generated once on host; must match DB volume |
| `API_KEY` | Generated hex key, minimum 24 characters | Separate host key |
| `BIND_ADDRESS` | `127.0.0.1` | Ansible sets `0.0.0.0` |
| `HTTP_PORT` | `8080` | Ansible sets `80` |
| `APP_IMAGE` | Defaults to `launchops:local` | Script exports commit-tagged ECR image |
| `APP_VERSION` | Defaults to `local` | Script exports commit SHA |
| `AWS_REGION` | Not needed locally | Ansible reads `/etc/launchops-region` |
| `BACKUP_BUCKET` | Not needed locally | Ansible reads `/etc/launchops-bucket` |
| `DATABASE_URL` | SQLite default in standalone Python | Compose constructs PostgreSQL URL |

`DATABASE_URL` in a standalone shell is separate from Compose's explicitly constructed environment. Never print full environment variables in public logs. Shell scripts source `.env`, so keep it root-owned and never place untrusted shell expressions in it.

### Terraform inputs

`region`: AWS region. `github_repository`: exact repository identity. `allowed_cidr`: restricted IPv4 range, normally your `/32`. `instance_type`: x86-64 EC2 size. `existing_oidc_provider_arn`: reuse an existing GitHub identity provider, or leave empty to create one.

### Release workflow inputs

`operation`: deploy/rollback/backup/restore. `backup_key`: required only for restore and must match `backups/YYYYMMDDTHHMMSSZ.dump`. `confirm_restore`: exactly `REPLACE-DATABASE` for restore. Branch must be `main`.

### Important paths on the host

`/opt/launchops`: active project. `/opt/launchops-tools`: Ansible virtual environment. `/etc/launchops-region`, `/etc/launchops-bucket`: bootstrap settings. `/var/log/cloud-init-output.log`: boot log. `/var/log/launchops-bootstrap-complete`: successful-bootstrap marker. `/etc/cron.d/launchops-*`: schedules. `/var/lock/launchops-operation.lock`: cooperating-operation lock. `.current-image`/`.previous-image`: release pointers.

## 24. Further reading

These official references explain the underlying tools. Interfaces, prices, and supported versions can change; use the current documentation when installing.

- [Python virtual environments](https://docs.python.org/3/tutorial/venv.html)
- [FastAPI tutorial](https://fastapi.tiangolo.com/tutorial/)
- [Docker Desktop installation](https://docs.docker.com/desktop/)
- [Compose startup ordering and health](https://docs.docker.com/compose/how-tos/startup-order/)
- [PostgreSQL pg_dump](https://www.postgresql.org/docs/16/app-pgdump.html)
- [PostgreSQL pg_restore](https://www.postgresql.org/docs/16/app-pgrestore.html)
- [Terraform AWS provider](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- [Ansible getting started](https://docs.ansible.com/ansible/latest/getting_started/index.html)
- [GitHub OIDC with AWS](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws)
- [AWS credentials action](https://github.com/aws-actions/configure-aws-credentials)
- [AWS Systems Manager SendCommand examples](https://docs.aws.amazon.com/systems-manager/latest/userguide/example_ssm_SendCommand_section.html)
- [SSM command logging to CloudWatch](https://docs.aws.amazon.com/systems-manager/latest/userguide/sysman-rc-setting-up-cwlogs.html)
- [AWS CLI installation](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html)
- [AWS pricing calculator](https://calculator.aws/)

You do not need to memorize this whole manual. Run one small step, inspect what happened, and explain it in your own words before moving on.

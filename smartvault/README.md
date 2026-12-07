# SmartVault — Digital Document Locker

SmartVault is a DigiLocker-inspired **independent** document locker portfolio project. It supports account registration/login, personal document storage, categorization, search, preview/download, trash/recovery, expiring share links, optional share passwords, SHA-256 fingerprints, audit events, an admin overview API, Docker Compose, Jenkins CI, Terraform S3 provisioning, and Kubernetes manifests.

> This is not the Government of India's DigiLocker and does not connect to Aadhaar, PAN, or government issuer APIs. Do not upload real Aadhaar, PAN, financial, medical, or other sensitive records to this learning deployment. It is a portfolio starter, not a certified production system.

## Architecture

- Frontend: React + Vite + responsive CSS
- API: Python Flask + JWT + SQLAlchemy
- Database: PostgreSQL (Compose); SQLite can be used for local Python development
- File storage: local Docker volume by default; optional private S3 bucket
- Delivery: Docker, Jenkins pipeline, Terraform, Kubernetes manifests

## Run locally (Docker)

Requirements: Docker Engine and Docker Compose plugin.

```bash
cp .env.example .env
# Edit .env. Set unique random secrets and a strong DB password.
docker compose up --build -d
docker compose ps
curl http://localhost:5000/health
```

Open **http://localhost**. Register an account. API health is at `http://localhost:5000/health`.

To stop:
```bash
docker compose down
```
To remove local database and uploaded files too:
```bash
docker compose down -v
```

## Run without Docker (API development)

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=sqlite:///smartvault.db
python run.py
```
In another terminal:
```bash
cd frontend
npm install
npm run dev
```
Vite runs at http://localhost:5173 and the API at http://localhost:5000.

## First admin account

Set `ADMIN_EMAIL` and `ADMIN_PASSWORD` in `.env` before starting the API. The API bootstraps that account with the admin role if it does not already exist. Admin endpoints:
- `GET /api/admin/overview`
- `GET /api/admin/users`

Use an access token from login as `Authorization: Bearer <token>`. Never commit `.env` or real credentials.

## API overview

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Create user |
| POST | `/api/auth/login` | Login |
| POST | `/api/auth/refresh` | Refresh access token |
| GET | `/api/auth/me` | Current user |
| GET/POST | `/api/documents` | List / upload |
| GET | `/api/documents/{id}/preview` | Preview |
| GET | `/api/documents/{id}/download` | Download |
| DELETE | `/api/documents/{id}` | Move to trash |
| POST | `/api/documents/{id}/restore` | Restore |
| DELETE | `/api/documents/{id}/permanent` | Permanently delete |
| POST | `/api/shares` | Create share |
| GET | `/api/shares` | List own shares |
| DELETE | `/api/shares/{token}` | Revoke share |
| POST | `/api/shares/public/{token}` | Public share metadata / password check |
| GET | `/api/verify/{id}` | Retrieve integrity hash |
| GET | `/api/admin/overview` | Admin metrics |

## S3 storage mode

1. Apply Terraform in `terraform/` to create a private encrypted/versioned bucket.
2. Set `STORAGE_MODE=s3` and `S3_BUCKET=<terraform output>` in the API environment.
3. Give the API workload an IAM role with only `s3:PutObject`, `s3:GetObject`, and `s3:DeleteObject` on that bucket's object ARN. Prefer workload identity/instance roles over static AWS keys.
4. Rebuild/redeploy the API.

Terraform:
```bash
cd terraform
terraform init
terraform plan -var="bucket_suffix=your-unique-suffix"
terraform apply -var="bucket_suffix=your-unique-suffix"
terraform output
```
Destroy only when you intend to delete the bucket resources:
```bash
terraform destroy -var="bucket_suffix=your-unique-suffix"
```
The bucket is private, blocks public access, enables AES-256 server-side encryption and versioning. Add lifecycle/backup policy appropriate to your environment.

## Kubernetes

The manifests are a deployment starting point, not a managed production platform. Before applying:
- Replace `YOUR_REGISTRY` in `k8s/api.yaml` and `k8s/web.yaml`.
- Create real secrets; do not commit `secrets.example.yaml`.
- Replace demo PostgreSQL password, use a PersistentVolumeClaim, and configure S3 storage (recommended) rather than ephemeral local container storage.
- Configure TLS ingress, resource quotas, network policies, backup/restore, external secrets and observability.

```bash
kubectl apply -f k8s/namespace.yaml
# Create your own Secret from a secure source; do not apply the example as-is.
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/postgres.yaml
kubectl apply -f k8s/api.yaml
kubectl apply -f k8s/web.yaml
kubectl -n smartvault get pods,svc
```

## Jenkins

The `Jenkinsfile` assumes a Jenkins agent with Python, Node.js, Docker CLI/daemon, and a Jenkins credential named `docker-registry` containing the registry path. Configure registry authentication on the agent. The pipeline compiles backend modules, builds frontend assets and Docker images, and pushes on `main`. Add automated tests, image scanning, signed artifacts and deployment approval gates before production.

## Security and limitations

- Passwords are hashed using Werkzeug; JWT access tokens protect user routes.
- User-owned document queries enforce ownership.
- File extensions are allow-listed and upload size is capped (default 20 MB).
- SHA-256 is a content fingerprint, not proof of issuer authenticity.
- Local Docker volume storage is for development. S3 mode uses SSE-S3; use HTTPS/TLS and strict IAM in cloud deployments.
- Password-protected share metadata checks a password, but the sample public download route intentionally disables direct download for password-protected shares pending a proper short-lived download grant. Do not advertise that flow as complete.
- Email verification, password reset, 2FA, OCR, malware scanning, encryption-at-rest with customer-managed keys, formal retention controls, rate limiting, robust migrations, and independent security testing are not implemented in this starter. Add these before production.
- Admin API is available, but the current frontend does not include a full admin console.

## Repository structure

```text
smartvault/
├── backend/app/             # Flask API, models, auth, document and share routes
├── frontend/src/            # React application
├── terraform/               # Private S3 bucket infrastructure
├── k8s/                     # Kubernetes manifests
├── scripts/                 # Local helper scripts
├── docker-compose.yml
├── Jenkinsfile
└── README.md
```

## Suggested interview demo

1. Register a test user and upload a sample PDF.
2. Search and preview/download the document.
3. Move it to trash and restore it.
4. Create an expiring share link and revoke it.
5. Show SHA-256 fingerprint and `/health`.
6. Explain Docker Compose, Jenkins pipeline, Terraform-created private S3 bucket, and Kubernetes deployment.

Use synthetic sample documents only.

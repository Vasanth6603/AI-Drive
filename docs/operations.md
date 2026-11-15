# Local Operations and Production Readiness

## Local services

- `db`: PostgreSQL 16 with pgvector extension image; persistent named volume.
- `api`: FastAPI HTTP service.
- `worker`: asynchronous document-processing entry point.
- `frontend`: Vite development server.
- `local_files`: named volume shared by API and worker for original and derived file data.

## Common commands

```powershell
Copy-Item .env.example .env
docker compose up --build
docker compose ps
docker compose logs -f api worker db
docker compose down
```

`docker compose down --volumes` permanently deletes the local database and uploaded files. Use only when you intend to reset local data.

## Health and failure handling

- `/health` currently confirms that the API process responds; it does not yet verify database readiness.
- Add readiness checks for database connectivity and worker/job availability before relying on the service operationally.
- Expose job state and safe failure categories to users. Keep stack traces in restricted server diagnostics only if they are scrubbed of document content and secrets.
- Make retries bounded and idempotent. Surface terminal failures with a user-actionable message.

## Backups and recovery (required before production)

- Define recovery point and recovery time objectives.
- Back up PostgreSQL and file objects together with a documented consistency procedure.
- Encrypt backups, restrict access, define retention, and periodically perform a restore exercise.
- Document permanent deletion behavior across originals, derived files, indexes, logs, and backups.

## Before a production deployment

- Pin and lock dependencies; build immutable container images.
- Add schema migrations and a controlled migration process.
- Configure HTTPS, secure headers, secret manager, least-privilege database/storage access, and network restrictions.
- Add rate limits, request/upload limits, parser resource limits, and malware/file safety controls.
- Configure structured redacted logs, metrics, alerting, and trace IDs.
- Review authentication, tenant isolation, authorization, AI data handling, and deletion behavior.
- Establish backup/restore and incident response procedures.
- Select a supported model/provider and document data retention and cost limits.
- Conduct a security review before allowing access beyond a trusted local environment.

# AI Drive Assistant

AI Drive Assistant is a private, AI-first document workspace. People store and organize files, find a document by describing what they remember, ask questions about their own documents, and request file creation, conversion, or translation.

The first release is intended to run on a developer's computer. It uses a modular backend and explicit storage/provider interfaces so a later cloud deployment can replace local storage and local infrastructure without changing the product's core workflows. This repository is an early implementation scaffold; it is not yet production-ready.

## Product scope agreed so far

### First-release requirements

- Multiple accounts on one installation. Accounts sign in with email and password.
- Strict isolation: each user's files, metadata, extracted text, embeddings, search results, and AI context belong only to that user. Sharing is out of scope for this release.
- 10 MB maximum upload size per file. Keep the limit configurable for later increases.
- Supported formats: DOCX, TXT, PDF, XLSX, and CSV. A format may be presented as supported only when the application can extract its content and make it searchable.
- Ask questions about a user's files and show the source file name in the answer.
- Search the user's drive. Whether users can constrain search to a folder is still undecided.
- Create a new file from a prompt or from user-provided reference files, in a requested supported format.
- Convert only between supported formats.
- Translate a file only when explicitly requested. Preserve the original and provide a translated downloadable file. Translation is expected to be a lower-frequency feature.
- Ask for user confirmation before creating, converting, translating, or deleting a file.
- In-app document editing is deferred.
- Keep diagnostic logs limited to what is needed to troubleshoot failures and improve reliability. Do not log document contents.

### Decisions still open

- Whether search defaults to the full drive and how folder-scoped search is exposed.
- Exact conversion pairs and formatting fidelity guarantees for each pair.
- Translation provider, supported languages, and whether translated output must preserve layout or only content.
- AI/model provider, embedding model, reranker, and whether model inference is local or hosted.
- Recycle-bin behavior and retention period.
- Account password reset, email verification, and session lifetime behavior.
- External Google Drive/OneDrive integrations are future work, not part of the initial local release.

See [docs/requirements.md](docs/requirements.md), [docs/architecture.md](docs/architecture.md), and [docs/table-schema.txt](docs/table-schema.txt) for the working specifications.

## Technology direction

| Layer | Initial direction |
|---|---|
| Web client | React + TypeScript + Vite |
| API | Python 3.12 + FastAPI |
| Application shape | Modular monolith |
| Database | PostgreSQL 16 with pgvector |
| ORM and migrations | SQLAlchemy 2 + Alembic (migration setup is pending) |
| File storage | Local filesystem behind a storage adapter |
| Background processing | Separate worker process; durable queue design is pending |
| Local orchestration | Docker Compose |
| Cloud direction | AWS; object storage and deployment topology to be decided before launch |

Avoid splitting this into microservices without a demonstrated operational need. Keep document parsing, search, storage, and AI workflows behind modules/interfaces so they can be changed independently.

## Repository layout

```text
.
├── backend/                 FastAPI API and background worker
│   └── app/                 Application package
├── frontend/                React + TypeScript client
├── docs/                    Product, architecture, schema, and operations notes
├── docker-compose.yml       Local development services
├── .env.example             Local configuration template (no real secrets)
└── README.md
```

## Prerequisites

- Docker Desktop with Docker Compose v2, or Python 3.12 and Node.js 22 for running components directly.
- Git.
- At least 2 GB of free disk space for containers and local document storage; more is needed as files are added.

## Start the local stack

1. Copy `.env.example` to `.env`.
2. Replace the local JWT secret and database password with unique development-only values. Do not commit `.env`.
3. Start the stack:

   ```powershell
   docker compose up --build
   ```

4. Open the frontend at <http://localhost:5173> and the API's OpenAPI page at <http://localhost:8000/docs>.
5. Stop the stack with `Ctrl+C`, then run `docker compose down`. Persistent database and file data remain in named volumes. To remove local data, use `docker compose down --volumes` only when you intend to delete it.

The current API only exposes a health endpoint and the frontend is an interaction placeholder. Authentication, migrations, upload, ingestion, search, and AI features are implementation work still to come. Do not put sensitive or irreplaceable documents in this prototype.

## Configuration

Configuration is supplied through environment variables. `.env.example` documents the local values. Production secrets must come from a secrets manager, not a checked-in file. Never reuse example credentials outside local development.

Current configuration includes database connection, JWT signing secret, local storage root, upload limit, and application environment. As features are implemented, new settings should be validated at startup and documented in `.env.example`.

## Engineering workflow

- Keep API request/response schemas explicit and version-compatible.
- Add database changes as forward migrations; do not rely on runtime `create_all` in deployed environments.
- Derive the user identity from the authenticated session/token. Never accept a user ID from an untrusted request as the authorization boundary.
- Scope every query and file operation to the authenticated user. Search filtering must happen before text/vector retrieval is returned to the model.
- Treat uploaded files as untrusted input. Validate actual content, size, and format; use safe temporary paths; do not trust file extensions or client MIME types.
- Run extraction/indexing as retryable background jobs. Use idempotency keys or deterministic job identity to avoid duplicate chunks and derived files on retries.
- Keep logs structured and useful but free of document text, prompts containing private content, credentials, and unnecessary personal information.
- Keep local filesystem paths out of API responses. Use opaque file IDs and authorization-checked download endpoints.
- Use dependency lockfiles for repeatable builds before production deployment. `requirements.txt` contains direct Python constraints, not a complete immutable production lock.

## Production-readiness status

This is a starting point, not a production deployment. Before exposing it to users, implement and review authentication, authorization, migrations, supported-format validation, malware/file safety controls, job recovery, audit events, backups, secret handling, rate limits, observability, and deployment security. See [docs/operations.md](docs/operations.md) and [docs/security-and-privacy.md](docs/security-and-privacy.md).

## Contribution notes

Keep changes focused by domain. Update the relevant specification when product behavior changes. New accepted formats require working extraction and indexing, and must be documented with known limitations. Destructive or data-losing behavior requires explicit confirmation in the product flow.

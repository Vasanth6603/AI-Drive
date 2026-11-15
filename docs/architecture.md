# Architecture

## Initial deployment shape

```text
React web client
      | HTTPS / JSON / upload and download streams
      v
FastAPI modular monolith  ---- PostgreSQL + pgvector
      |                               |
      | local storage adapter         | durable job records / search index
      v                               v
Local file volume              Background worker
```

For local development, Docker Compose runs the database, API, worker, and frontend. The API and worker share the local file volume. The same application modules should later use an S3 storage adapter in AWS.

## Backend module boundaries

- `auth`: registration, sign-in, password hashing, token/session lifecycle.
- `users`: account settings and ownership context.
- `files`: metadata and user-facing file operations.
- `folders`: nested folder operations and ownership checks.
- `storage`: local/S3 adapter contract; opaque keys only.
- `ingestion`: type validation, safe extraction, normalization, chunking, embeddings.
- `jobs`: durable status, retries, idempotency, and worker coordination.
- `search`: metadata filters, keyword/vector retrieval, document aggregation.
- `assistant`: retrieval-grounded responses and user-confirmed actions.
- `transform`: supported-format conversion, file generation, and translation.
- `audit`: allowlisted security and diagnostic events.

## Ingestion lifecycle

1. Authenticate and authorize the user.
2. Stream upload into a temporary location while enforcing the 10 MiB limit and calculating a content hash.
3. Validate file signature/content against the accepted format; reject mismatches and unsafe files.
4. Store the original under an opaque storage key and create metadata plus an idempotent processing job.
5. Return the file record and processing status without waiting for extraction.
6. Worker extracts text, records supported location metadata, chunks content, creates embeddings, and marks the file ready.
7. On failure, store a safe error category and expose a retryable status. Never write extracted content to operational logs.

Do not mark a file searchable until its required extraction/indexing steps succeed. Parser and archive limits, malware scanning, and resource isolation must be designed before accepting untrusted uploads in a network-accessible deployment.

## Search and question answering

Search accepts a caller-derived owner identity and optional scope. Authorization predicates are applied to every retrieval path before candidate text is returned. The initial design supports hybrid keyword and vector retrieval with document-level aggregation. Model, embedding, reranking, chunking, and thresholds are undecided and should be selected based on representative documents and quality evaluation.

Answers return the source file name. The assistant must not claim a file supports an answer unless retrieved evidence supports it. Whether to include snippets or page/section references later is open.

## Storage migration path

Use a storage interface with operations such as put, open/read, delete, and metadata lookup. Persist only opaque storage keys in PostgreSQL. The local implementation writes to a configured root; the cloud implementation can map keys to S3 objects. Keep authorization in the application layer and issue downloads only after ownership checks.

## Scaling path

1. Local Compose: one API, one worker, PostgreSQL/pgvector, local file volume.
2. Single AWS deployment: containerized API and workers, managed PostgreSQL, S3, centralized secrets and logs, backups, TLS, health checks.
3. Scale API and workers horizontally only after queue throughput and database metrics justify it. Keep the modular monolith until there is a concrete operational reason to split services.

Do not treat this as a finalized AWS design; networking, identity, encryption, backup objectives, deployment strategy, and cost targets need a later architecture decision.

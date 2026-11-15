# Product Requirements — AI Drive Assistant

Status: working requirements, recorded from product discovery. Items marked **Open** must be decided before the corresponding feature is finalized.

## Product goal

Help an individual find, understand, create, and manage their documents using natural language while keeping each account's data private from other accounts.

## Users and access

- Initial audience: individuals using a local installation.
- One installation supports multiple accounts.
- Sign-in method: email and password.
- Sharing and collaboration between accounts: excluded from first release.
- Authorization is always enforced by the backend; frontend filtering is never a security boundary.

## Files and folders

- Initial file types: DOCX, TXT, PDF, XLSX, CSV.
- Maximum upload size: 10 MiB / 10,485,760 bytes, configurable.
- Every accepted type must be extractable and searchable. If extraction/indexing is unsupported or fails, the item must show a clear processing failure and must not be represented as searchable.
- Users can upload, create, download, convert, translate, and delete files. In-app editing is deferred.
- Creation accepts a user prompt and optionally reference files. The result uses a requested supported format.
- Conversion is limited to the supported-format set. Exact conversion matrix and fidelity behavior are **Open**.
- Translation is explicit and infrequent; preserve original, create a separate derived file, and allow download. Language/provider/layout details are **Open**.
- Folder organization is part of the product. Whether folder selection constrains search is **Open**.

## Assistant and search

- Users ask questions about the documents they own.
- Search should identify documents from remembered content, not filenames alone.
- Answers show the source file name. Page/section citations are not required for the first release.
- Retrieval must be restricted to the authenticated user's authorized documents before context is supplied to an AI model.
- Assistant actions that create, convert, translate, or delete files require explicit user confirmation before execution.
- Exact UI for confirmation, conversation persistence, model, retrieval parameters, and behavior when evidence is insufficient remain **Open**.

## Privacy and diagnostics

- No cross-account document retrieval or context mixing.
- Do not place extracted document content, user prompts containing document content, passwords, tokens, or raw file data in operational logs.
- Log only diagnostic details needed to diagnose failures and reliability: event type, opaque IDs, stage, safe error category, and timing where useful.
- Retention and deletion semantics for trash, derived outputs, and backups are **Open**.

## Non-functional requirements

- Local-first deployment with an intentional path to AWS.
- Start with a modular monolith and a separate worker process, not a microservice fleet.
- Long-running extraction, indexing, conversion, and translation must not block the upload request.
- Background processing needs visible status, safe retries, idempotency, and failure reporting.
- Storage and model providers should be replaceable through interfaces/configuration.
- Production release requires migrations, backups/restore procedures, secret management, monitoring, and security review.

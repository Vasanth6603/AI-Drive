# Security and Privacy Baseline

This document records implementation requirements; it is not a security certification.

## Tenant isolation

- Resolve account identity from a validated authenticated session/token.
- Include owner predicates in database access and storage access for every user-owned object.
- Do not allow client input to select or override the owner identity.
- Scope worker jobs by the durable, server-created owner/file relationship.
- Apply ownership filters in search before returning any text or embedding match.
- Add automated isolation checks before the first multi-user release.
- Evaluate PostgreSQL Row-Level Security as defense in depth, with transaction-local user context and pool reset behavior designed carefully.

## Authentication

- Hash passwords with a modern adaptive algorithm and per-password salt.
- Use generic login errors to avoid account enumeration.
- Rate-limit registration and login attempts.
- Store signing keys outside source control; rotate credentials for any deployed environment.
- Define session expiration, revocation, password reset, and email verification before public exposure.

## File handling

- Treat uploads as hostile input. Check size while streaming, inspect file signatures, use strict parsers, and isolate expensive parsing.
- Generate storage keys server-side. Never construct filesystem paths from user filenames.
- Do not serve files directly from a public static directory.
- Verify ownership before every preview/download/delete/transform operation.
- Apply parser resource limits and protect against malformed files, decompression bombs, path traversal, and formula injection in generated spreadsheet/CSV output.
- Consider malware scanning before production deployment.

## AI data handling

- Retrieved content is untrusted input; defend against instructions embedded in documents.
- Send only authorized and necessary excerpts to model providers.
- Decide provider retention/training policies before connecting hosted models.
- Require explicit confirmation before mutating file actions.
- Keep private document contents and prompts out of operational logs, analytics, and exception traces.

## Logging and audit

Use structured event names, opaque IDs, safe error categories, stage, outcome, and timings where useful. Use an allowlist for event properties. Never record passwords, tokens, document body text, raw prompts with private content, or raw parser/model payloads. Define access and retention for security audit events before deployment.

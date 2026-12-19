# CODEMIND architecture

## Monorepo boundaries

- `frontend/` contains the Next.js App Router application, reusable UI, route-level screens, and browser-to-API client.
- `backend/` contains the FastAPI application and future domain modules for authentication, repository ingestion, parsing, retrieval, analysis, and reviews.
- `infrastructure/` is reserved for deployment-specific assets. Local service orchestration lives in the root `docker-compose.yml`.
- `scripts/` contains local developer utilities. `docs/` contains architecture, API, database, security, and deployment notes.

## Current runtime

The marketing, account-entry, and workspace screens are rendered by the frontend. The backend exposes account endpoints and database readiness under `/api/v1`. Signup and signin issue JWT bearer access tokens; protected routes share a dependency that validates the token and loads the account. The API connects to a PostgreSQL database configured by `DATABASE_URL`; Redis is provisioned in local Compose for future worker use but is not connected yet. Repository and analysis views remain empty until their API integrations are implemented and provide real data.

## Intended first production slice

1. Authenticate a user and enforce organization and repository access.
2. Connect a narrowly scoped GitHub App installation.
3. Pin repository content to an immutable commit and enqueue indexing.
4. Parse supported source files, store symbols and chunks, and build hybrid retrieval.
5. Answer repository questions using retrieved evidence and validate every citation.

Repository ingestion must never execute source code. Generated tests must run only in isolated, resource-limited workers.

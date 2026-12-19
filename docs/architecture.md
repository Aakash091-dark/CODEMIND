# CODEMIND architecture

## Monorepo boundaries

- `frontend/` contains the Next.js App Router application, reusable UI, route-level screens, and browser-to-API client.
- `backend/` contains the FastAPI application and future domain modules for authentication, repository ingestion, parsing, retrieval, analysis, and reviews.
- `infrastructure/` is reserved for deployment-specific assets. Local service orchestration lives in the root `docker-compose.yml`.
- `scripts/` contains local developer utilities. `docs/` contains architecture, API, database, security, and deployment notes.

## Current runtime

The marketing, account-entry, and product-preview screens are rendered by the frontend. The backend currently exposes only `GET /api/v1/health`. PostgreSQL with pgvector and Redis are available in local Compose, but the API does not connect to either service yet. Product screens intentionally use labelled sample data.

## Intended first production slice

1. Authenticate a user and enforce organization and repository access.
2. Connect a narrowly scoped GitHub App installation.
3. Pin repository content to an immutable commit and enqueue indexing.
4. Parse supported source files, store symbols and chunks, and build hybrid retrieval.
5. Answer repository questions using retrieved evidence and validate every citation.

Repository ingestion must never execute source code. Generated tests must run only in isolated, resource-limited workers.

# Database

The local Compose environment includes PostgreSQL with the pgvector extension-capable image and Redis. These services are infrastructure only: the current backend does not open database or Redis connections, run migrations, or persist user data.

The first persistence-backed implementation should add Alembic migrations and UUID-keyed records for organizations, memberships, integrations, repositories, immutable snapshots, source files, symbols, chunks, analysis findings, conversations, and background jobs. Every repository-scoped query must verify organization access. Store vectors against the snapshot they describe and index by repository, commit, and file path.

Never store provider credentials as plaintext. Keep large immutable snapshots in object storage when repository size makes relational storage inappropriate.

# Database

The API connects to the configured PostgreSQL database (`DATABASE_URL`) using SQLAlchemy and Psycopg 3. In deployment this can be a Neon PostgreSQL database. Docker Compose no longer starts a local PostgreSQL instance; set the Neon URL in the root `.env`. Redis remains available for future background-job use but is not connected yet.

Alembic migrations create the UUID-keyed `users` table. Apply them with `python -m alembic upgrade head` from `backend/` or allow the backend container entrypoint to apply them before startup. Account records include a normalized unique email, display name, Argon2 password hash, and creation timestamp; plaintext passwords are never stored. The GitHub integration adds a connection flag, GitHub account metadata, encrypted OAuth token, and expiring one-time OAuth state fields to each user row. The Fernet key is configuration, not database data; keep it stable and backed up separately from the database.

Add migrations for organizations, memberships, integrations, repositories, immutable snapshots, source files, symbols, chunks, analysis findings, conversations, and background jobs as those persistence-backed features are implemented. Every repository-scoped query must verify organization access. Store vectors against the snapshot they describe and index by repository, commit, and file path.

Never store provider credentials as plaintext. Keep large immutable snapshots in object storage when repository size makes relational storage inappropriate.

# Database migrations

Alembic migrations manage PostgreSQL schema changes. The initial migration creates the persistent `users` table.

Run `python -m alembic upgrade head` from the backend directory with `DATABASE_URL` configured. Production containers apply pending migrations before launching the API.

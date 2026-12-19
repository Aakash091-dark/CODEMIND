# Local development and deployment

## Local Compose

1. Copy `.env.example` to `.env` and keep the values local.
2. Set `DATABASE_URL` to a Neon PostgreSQL URL with TLS enabled and `CODEMIND_SECRET_KEY` to a unique random value of at least 32 characters.
3. Run `docker compose up --build`. The backend applies pending Alembic migrations before serving traffic.
4. Open the frontend at `http://localhost:3000`, API at `http://localhost:8000`, and API docs at `http://localhost:8000/docs`.
5. Stop the local stack with `docker compose down`. Account data is stored in the configured Neon database.

The current frontend and API are runnable. Redis is provisioned for future background work but is not yet used by the API.

## Frontend without Docker

```powershell
Set-Location frontend
npm ci
npm run dev
```

## Backend without Docker

```powershell
Set-Location backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

Production identity, secret management, observability, and job workers still need to be designed and implemented before handling customer source code. Rotate any credentials shared in chat, logs, or source control.

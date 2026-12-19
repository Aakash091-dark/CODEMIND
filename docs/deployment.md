# Local development and deployment

## Local Compose

1. Copy `.env.example` to `.env` and keep the values local.
2. Run `docker compose up --build`.
3. Open the frontend at `http://localhost:3000`, API at `http://localhost:8000`, and API docs at `http://localhost:8000/docs`.
4. Stop the local stack with `docker compose down`. Add `-v` only when intentionally discarding local database/cache volumes.

The current frontend and API are runnable. PostgreSQL and Redis are provisioned but are not yet wired to the API.

## Frontend without Docker

```powershell
Set-Location frontend
npm ci
npm run dev
```

## Backend without Docker

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements-dev.txt
python -m uvicorn app.main:app --app-dir backend --reload
```

Production deployment, identity, managed databases, secret management, observability, and job workers still need to be designed and implemented before handling customer source code.

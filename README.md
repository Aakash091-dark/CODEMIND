# CODEMIND

CODEMIND is a repository-intelligence product prototype organized as a frontend/backend monorepo. The Next.js frontend includes marketing pages, account-entry previews, and routed product screens; the FastAPI backend provides a documented, tested API foundation.

## Project structure

```text
codemind/
├── frontend/
│   ├── public/
│   └── src/
│       ├── app/
│       │   ├── (marketing)/       # Landing, features, pricing
│       │   ├── (auth)/            # Login and registration previews
│       │   └── (dashboard)/       # Product routes
│       ├── components/            # Workspace, UI, and product components
│       ├── hooks/
│       ├── lib/
│       ├── services/
│       ├── stores/
│       ├── styles/
│       └── types/
├── backend/
│   ├── app/
│   │   ├── api/v1/                # Versioned HTTP API
│   │   ├── core/                  # Settings and shared runtime
│   │   ├── models/ schemas/ repositories/
│   │   ├── services/              # Domain integration boundaries
│   │   ├── workers/ prompts/ utils/ tests/
│   ├── migrations/
│   ├── Dockerfile
│   └── requirements*.txt
├── infrastructure/
├── scripts/
├── docs/
├── docker-compose.yml
└── .env.example
```

## Run locally

### Docker Compose

Requirements: Docker Desktop with Compose.

```powershell
Copy-Item .env.example .env
# Set DATABASE_URL to a NEW Neon connection string after rotating
# the credential shared in chat. Replace CODEMIND_SECRET_KEY with a
# randomly generated secret of at least 32 characters.
docker compose up --build
```

Open the frontend at [http://localhost:3000](http://localhost:3000), the API at [http://localhost:8000](http://localhost:8000), and interactive API docs at [http://localhost:8000/docs](http://localhost:8000/docs).

### Frontend

Requirements: Node.js 20.9 or later.

```powershell
Set-Location frontend
npm ci
npm run dev
```

### Backend

Requirements: Python 3.11 or later.

```powershell
Set-Location backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

The backend reads `DATABASE_URL` and `CODEMIND_SECRET_KEY` from its environment or the root `.env`. Use the `postgresql+psycopg://` driver prefix; Neon connection strings must enable TLS (`sslmode=require`). Never commit `.env` or paste a database URL into source code.

To enable GitHub, create a GitHub OAuth App with callback URL `http://localhost:8000/api/v1/github/callback`. Put its client ID and secret in `CODEMIND_GITHUB_CLIENT_ID` and `CODEMIND_GITHUB_CLIENT_SECRET` in `.env`, and set `CODEMIND_GITHUB_TOKEN_ENCRYPTION_KEY` to a new Fernet key generated with `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`. The configured OAuth scope allows access to all repositories the user can access, including private repositories, and includes write permissions granted by GitHub's `repo` scope. Keep these values private and stable; losing the encryption key prevents access to stored connections. For Docker, recreate the backend after setting these values.

`python main.py` applies pending Alembic migrations before starting the development server. To run migrations separately, use `python -m alembic upgrade head`, then `python -m uvicorn app.main:app --reload`.

Run backend tests from the repository root with `python -m pytest backend\app\tests`.

## Current implementation and boundaries

The API persists user accounts in the configured PostgreSQL database and includes signup, signin, current-user, signout, and health endpoints. Passwords are Argon2-hashed; signup/signin return signed JWT bearer tokens containing the user's ID and identity claims. The frontend stores the access token for the current browser tab and sends it as `Authorization: Bearer ...` on authenticated API calls. Database changes use Alembic migrations.

GitHub OAuth connection and authorized repository listing are implemented. Repository indexing, real AI answers, scanner execution, and sandboxed tests remain future work. The frontend no longer displays fabricated repository, analysis, usage, or analytics values; product screens show empty states until those services provide real data. The signed-in account profile is loaded from the API.

See [docs/architecture.md](docs/architecture.md), [docs/api.md](docs/api.md), [docs/database.md](docs/database.md), [docs/security.md](docs/security.md), and [docs/deployment.md](docs/deployment.md) for implementation boundaries and next steps.

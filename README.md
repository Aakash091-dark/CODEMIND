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
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements-dev.txt
python -m uvicorn app.main:app --app-dir backend --reload
```

Run backend tests from the repository root with `python -m pytest backend\app\tests`.

## Current implementation and boundaries

The public pages and product routes work, with interactive demo data shared across dashboard routes. The API currently implements only `GET /api/v1/health`; Postgres and Redis are available in Compose but are not yet connected. Authentication, GitHub OAuth, repository indexing, real AI answers, scanner execution, and sandboxed tests remain future work. The interface identifies itself as demo mode and does not claim that sample metrics are live analysis.

See [docs/architecture.md](docs/architecture.md), [docs/api.md](docs/api.md), [docs/database.md](docs/database.md), [docs/security.md](docs/security.md), and [docs/deployment.md](docs/deployment.md) for implementation boundaries and next steps.

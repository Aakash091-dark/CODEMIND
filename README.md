# CODEMIND

CODEMIND is a repository-intelligence product prototype with **completely local AI** powered by Ollama. The system includes a Next.js frontend and FastAPI backend organized as a monorepo, featuring AI code assistance, security analysis, and automated test generation—all running locally without cloud API dependencies.

## 🚀 Key Features

### Local AI Intelligence (NEW!)
- **Repository-Aware Assistant**: Ask questions about your codebase using RAG (Retrieval-Augmented Generation)
- **Vector Similarity Search**: Powered by pgvector for semantic code search
- **AI Code Analysis**: Automated security scanning with AI-powered explanations
- **Test Generation**: AI-generated pytest test cases with property-based testing
- **Isolated Execution**: Docker-based test runner for safe code execution
- **100% Local**: No paid API keys, no cloud dependencies, runs entirely on your machine

### Core Features
- **GitHub Integration**: OAuth-based repository imports
- **Code Analysis**: Semgrep, Ruff, and Bandit security scanning
- **Symbol Parsing**: Python AST-based code structure analysis
- **Dependency Graphs**: Visualize module relationships
- **ZIP Upload**: Import local or private repositories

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

### Quick Start with AI Features

**Prerequisites:**
1. Docker Desktop (for test execution)
2. PostgreSQL with pgvector extension
3. Ollama installed and running

**Setup AI Engine:**

```powershell
# Install Ollama (Windows)
# Download from https://ollama.ai

# Pull AI models
ollama pull qwen2.5-coder:3b
ollama pull deepseek-r1:8b

# Start Ollama
ollama serve
```

See [docs/ai-setup.md](docs/ai-setup.md) for detailed AI setup instructions.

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

Requirements: Python 3.11 or later, Ollama (optional for AI features).

```powershell
Set-Location backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

# Run migrations (includes pgvector setup)
python -m alembic upgrade head

# Build test runner image
docker build -t codemind-test-runner:latest -f Dockerfile.test-runner .

# Start server
python main.py
```

The backend reads `DATABASE_URL` and `CODEMIND_SECRET_KEY` from its environment or the root `.env`. Use the `postgresql+psycopg://` driver prefix; Neon connection strings must enable TLS (`sslmode=require`). Never commit `.env` or paste a database URL into source code.

Users configure their own GitHub OAuth App in **Settings → GitHub**. CODEMIND displays the setup steps and callback URL, and encrypts the Client Secret on the backend. The operator only configures CODEMIND's public frontend/callback URLs; users never give the operator a GitHub password or personal access token. See the [GitHub connection guide](docs/github-setup.md).

`python main.py` applies pending Alembic migrations before starting the development server. To run migrations separately, use `python -m alembic upgrade head`, then `python -m uvicorn app.main:app --reload`.

Run backend tests from the repository root with `python -m pytest backend\app\tests`.

## Current implementation and boundaries

### ✅ Implemented Features

**Backend (Python + FastAPI):**
- User authentication with JWT and Argon2 password hashing
- GitHub OAuth integration for repository access
- Repository imports (GitHub, public URLs, ZIP uploads)
- **Local AI Intelligence Engine** ⭐:
  - Ollama integration with health monitoring
  - Semantic code search using pgvector and sentence-transformers
  - RAG-based code assistant with automatic repository indexing
  - AI-enhanced security analysis (Semgrep, Ruff, Bandit)
  - AI fix suggestions with detailed explanations
  - AI test generation with Hypothesis support
  - Docker-isolated test execution with coverage reporting
- **Persistence & Activity Logging** ⭐:
  - Analysis results caching (run once, view anytime)
  - Test run history with execution results
  - Comprehensive activity logs (audit trail)
  - Historical data APIs for frontend
- Python symbol parsing with Tree-sitter
- Dependency graph generation
- Database migrations with Alembic

**Frontend (Next.js + TypeScript):**
- Marketing pages (landing, features, pricing)
- Authentication flows (signup, signin)
- Repository dashboard with empty states
- GitHub connection setup UI
- Repository import interfaces
- **Ready for Integration:**
  - Analysis history display
  - Test history and execution results
  - Activity log timeline
  - Detailed result modals

### 🚧 In Progress / Future Work

- **Frontend AI Integration**: Connect AI assistant chat UI to backend
- **Analysis Dashboard**: Visualize security findings with AI insights
- **Test UI**: Interactive test generation and execution interface
- **Coverage Visualization**: Display test coverage metrics
- **GitHub Repository Indexing**: Auto-index on import (currently manual)
- **Multi-language Support**: Extend beyond Python
- **Real-time Updates**: WebSocket-based progress notifications

### Technical Stack

**AI & ML:**
- Ollama (local LLM inference)
- Qwen 2.5 Coder (primary code model)
- DeepSeek R1 (reasoning model)
- sentence-transformers (embeddings)
- pgvector (vector similarity search)

**Analysis Tools:**
- Semgrep (security patterns)
- Ruff (Python linting)
- Bandit (Python security)
- Tree-sitter (AST parsing)

**Testing:**
- pytest + pytest-cov
- Hypothesis (property-based testing)
- Docker (isolated execution)
- coverage.py

**Backend:**
- FastAPI + Uvicorn
- SQLAlchemy + Alembic
- PostgreSQL + pgvector
- httpx (async HTTP)

**Frontend:**
- Next.js 14 + React 18
- TypeScript
- Tailwind CSS
- Zustand (state management)

See [docs/architecture.md](docs/architecture.md), [docs/api.md](docs/api.md), [docs/database.md](docs/database.md), [docs/security.md](docs/security.md), [docs/ai-setup.md](docs/ai-setup.md), and [docs/deployment.md](docs/deployment.md) for implementation details.

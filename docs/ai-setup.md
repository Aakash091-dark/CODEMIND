# CODEMIND AI Intelligence Setup Guide

This guide walks you through setting up CODEMIND's completely local, free AI intelligence engine powered by Ollama.

## Prerequisites

- **Hardware**: 16 GB RAM minimum (32 GB recommended), NVIDIA GPU optional but recommended
- **Docker Desktop**: For isolated test execution
- **PostgreSQL**: Version 12+ with pgvector extension support

## 1. Install Ollama

### Windows

Download and install Ollama from [ollama.ai](https://ollama.ai):

```powershell
# Download installer from https://ollama.ai/download/windows
# Run the installer

# Verify installation
ollama --version
```

### Linux

```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

### macOS

```bash
brew install ollama
```

## 2. Pull Required Models

CODEMIND uses two models for different tasks:

```powershell
# Primary code model (required) - 2.6 GB
ollama pull qwen2.5-coder:3b

# Optional reasoning model for complex queries - 8.9 GB
ollama pull deepseek-r1:8b
```

**Note**: Model names in Ollama use full version tags. Update your `.env` to match:

```env
CODEMIND_OLLAMA_CODE_MODEL=qwen2.5-coder:3b
CODEMIND_OLLAMA_REASONING_MODEL=deepseek-r1:8b
```

### Alternative Smaller Models (for 16 GB RAM)

If you have memory constraints:

```powershell
# Lighter code model - 1.5 GB
ollama pull qwen2.5-coder:1.5b

# Or use the same model for both
CODEMIND_OLLAMA_CODE_MODEL=qwen2.5-coder:1.5b
CODEMIND_OLLAMA_REASONING_MODEL=qwen2.5-coder:1.5b
```

## 3. Start Ollama Service

```powershell
# Start Ollama (runs on http://localhost:11434 by default)
ollama serve
```

**Tip**: Keep this terminal open or run Ollama as a system service.

## 4. Enable pgvector Extension

Connect to your PostgreSQL database and enable pgvector:

```sql
-- Connect to your database
\c your_database_name

-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Verify installation
SELECT * FROM pg_extension WHERE extname = 'vector';
```

### For Neon (Managed PostgreSQL)

pgvector is automatically available in Neon databases. No action required.

## 5. Configure CODEMIND

Update your `.env` file with AI settings:

```env
# LLM Configuration
CODEMIND_LLM_PROVIDER=ollama
CODEMIND_OLLAMA_BASE_URL=http://localhost:11434
CODEMIND_OLLAMA_CODE_MODEL=qwen2.5-coder:3b
CODEMIND_OLLAMA_REASONING_MODEL=deepseek-r1:8b
CODEMIND_LLM_TIMEOUT_SECONDS=120

# Test Runner
CODEMIND_TEST_RUNNER_IMAGE=codemind-test-runner:latest
```

## 6. Install Python Dependencies

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

This includes:
- `sentence-transformers`: For local embeddings
- `pgvector`: PostgreSQL vector similarity search
- `hypothesis`: Property-based testing
- `pytest-cov`: Test coverage

## 7. Run Database Migrations

```powershell
cd backend
python -m alembic upgrade head
```

This creates the `code_embeddings` table with vector support.

## 8. Build Test Runner Image

```powershell
cd backend
docker build -t codemind-test-runner:latest -f Dockerfile.test-runner .
```

## 9. Verify Installation

Start the backend:

```powershell
cd backend
python main.py
```

Check the AI health endpoint:

```powershell
# Get your auth token first
$token = "your_jwt_token_here"

# Check LLM health
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/intelligence/llm/health" `
    -Headers @{Authorization="Bearer $token"}
```

Expected response:
```json
{
  "status": "healthy",
  "available": true,
  "code_model": "qwen2.5-coder:3b",
  "code_model_available": true,
  "reasoning_model": "deepseek-r1:8b",
  "reasoning_model_available": true,
  "message": "All models available"
}
```

## Features Overview

### 1. AI Code Assistant

**Endpoint**: `POST /api/v1/intelligence/chat`

Features:
- Repository-aware question answering
- Automatic code indexing with embeddings
- Vector similarity search for relevant code
- Citation of source files and line numbers
- Optional reasoning mode for complex questions

**How it works**:
1. First query: Indexes repository (generates embeddings)
2. Query embedding generated
3. Top-10 similar code chunks retrieved
4. LLM generates answer with citations

### 2. AI-Enhanced Code Analysis

**Endpoint**: `POST /api/v1/intelligence/analysis`

Request body:
```json
{
  "repository_id": "repo_id",
  "source_type": "github",
  "use_ai": true
}
```

Features:
- Runs Semgrep, Ruff, and Bandit scanners
- AI summary of critical issues
- Overall code health assessment

### 3. AI Fix Suggestions

**Endpoint**: `POST /api/v1/intelligence/analysis/suggest-fix`

Features:
- Detailed explanation of security/quality issues
- Concrete fix suggestions
- Code examples

### 4. AI Test Generation

**Endpoint**: `POST /api/v1/intelligence/tests/generate`

Features:
- Generates pytest test cases for functions/classes
- Covers normal, boundary, invalid, empty, and exception cases
- Syntax validated before returning
- Includes property-based tests when appropriate

### 5. Isolated Test Execution

**Endpoint**: `POST /api/v1/intelligence/tests/run`

Features:
- Docker-isolated execution (no host access)
- Coverage.py integration
- Resource limits (CPU, memory, PIDs)
- Network disabled
- Read-only filesystem

## Performance Tuning

### Memory Optimization

If you experience memory issues:

1. **Use smaller models**:
   ```env
   CODEMIND_OLLAMA_CODE_MODEL=qwen2.5-coder:1.5b
   ```

2. **Reduce embedding batch size**: Edit `backend/app/services/embeddings/embedding_service.py`:
   ```python
   batch_size=16,  # Default is 32
   ```

3. **Limit context size**: Edit `backend/app/services/intelligence/code_assistant.py`:
   ```python
   MAX_CONTEXT_LENGTH = 12_000  # Default is 24_000
   ```

### GPU Acceleration

Ollama automatically uses GPU if available. Verify with:

```powershell
ollama ps
```

Should show GPU usage when model is loaded.

### Embedding Model

Default: `all-MiniLM-L6-v2` (384 dimensions, 80 MB)

For better quality (requires more RAM):
```python
# Edit backend/app/services/embeddings/embedding_service.py
MODEL_NAME = "all-mpnet-base-v2"  # 768 dimensions, 420 MB
EMBEDDING_DIM = 768
```

Then update migration `0005_add_code_embeddings.py` to use `Vector(768)`.

## Troubleshooting

### "Could not reach Ollama"

```powershell
# Check if Ollama is running
curl http://localhost:11434/api/tags

# If not, start it
ollama serve
```

### "Model not found"

```powershell
# List available models
ollama list

# Pull missing model
ollama pull qwen2.5-coder:3b
```

### "sentence-transformers not installed"

```powershell
pip install sentence-transformers
```

### "pgvector extension not found"

Your PostgreSQL version may not support pgvector. Options:
1. Use Neon (has pgvector built-in)
2. Install pgvector from source
3. Disable RAG features (fall back to keyword search)

### Docker test runner fails

```powershell
# Rebuild the image
docker build -t codemind-test-runner:latest -f backend/Dockerfile.test-runner backend

# Check Docker is running
docker ps
```

### High memory usage

Embeddings are cached in RAM. To clear:

```powershell
# Restart the backend
# Or reduce MAX_RETRIEVED_CHUNKS in rag_service.py
```

## Security Notes

1. **Never commit `.env`**: Contains database credentials
2. **Code embeddings contain source**: Stored in PostgreSQL
3. **Test isolation**: Generated tests run in Docker with:
   - No network access
   - Read-only filesystem
   - Limited CPU/memory
   - Dropped capabilities
4. **Model locality**: All LLM inference happens locally, no data leaves your machine

## Next Steps

1. Import a repository (GitHub or ZIP)
2. Try the AI assistant: Ask "What does this repository do?"
3. Run code analysis with AI explanations
4. Generate and run tests for a function
5. Check the frontend dashboard for results

## Resources

- [Ollama Documentation](https://github.com/ollama/ollama)
- [pgvector Documentation](https://github.com/pgvector/pgvector)
- [sentence-transformers Documentation](https://www.sbert.net/)
- [Qwen Coder Model](https://huggingface.co/Qwen/Qwen2.5-Coder)

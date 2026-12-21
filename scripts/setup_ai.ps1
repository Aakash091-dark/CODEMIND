# CODEMIND AI Setup Script
# Automates the setup of local AI features

Write-Host "CODEMIND Local AI Intelligence Engine Setup" -ForegroundColor Cyan
Write-Host "=" * 60

# Check if Ollama is installed
Write-Host "`nChecking Ollama installation..." -ForegroundColor Yellow
$ollamaInstalled = Get-Command ollama -ErrorAction SilentlyContinue

if (-not $ollamaInstalled) {
    Write-Host "✗ Ollama is not installed" -ForegroundColor Red
    Write-Host "  Please download and install from: https://ollama.ai" -ForegroundColor Yellow
    Write-Host "  Then run this script again." -ForegroundColor Yellow
    exit 1
}

Write-Host "✓ Ollama is installed" -ForegroundColor Green

# Check if Ollama is running
Write-Host "`nChecking if Ollama is running..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -Method GET -TimeoutSec 5 -ErrorAction Stop
    Write-Host "✓ Ollama is running" -ForegroundColor Green
} catch {
    Write-Host "✗ Ollama is not running" -ForegroundColor Red
    Write-Host "  Starting Ollama..." -ForegroundColor Yellow
    Start-Process -FilePath "ollama" -ArgumentList "serve" -WindowStyle Hidden
    Start-Sleep -Seconds 3
    Write-Host "✓ Ollama started" -ForegroundColor Green
}

# Check and pull models
Write-Host "`nChecking AI models..." -ForegroundColor Yellow

$models = ollama list | Out-String
$codeModelInstalled = $models -match "qwen2.5-coder"
$reasoningModelInstalled = $models -match "deepseek-r1"

if (-not $codeModelInstalled) {
    Write-Host "✗ Code model (qwen2.5-coder:3b) not found" -ForegroundColor Red
    Write-Host "  Pulling model (2.6 GB download)..." -ForegroundColor Yellow
    ollama pull qwen2.5-coder:3b
    Write-Host "✓ Code model installed" -ForegroundColor Green
} else {
    Write-Host "✓ Code model (qwen2.5-coder) is installed" -ForegroundColor Green
}

if (-not $reasoningModelInstalled) {
    Write-Host "⚠ Reasoning model (deepseek-r1:8b) not found" -ForegroundColor Yellow
    $installReasoning = Read-Host "  Install reasoning model? (8.9 GB download, optional) [y/N]"
    if ($installReasoning -eq "y" -or $installReasoning -eq "Y") {
        Write-Host "  Pulling model..." -ForegroundColor Yellow
        ollama pull deepseek-r1:8b
        Write-Host "✓ Reasoning model installed" -ForegroundColor Green
    } else {
        Write-Host "  Skipping reasoning model (you can install it later)" -ForegroundColor Yellow
    }
} else {
    Write-Host "✓ Reasoning model (deepseek-r1) is installed" -ForegroundColor Green
}

# Check Docker
Write-Host "`nChecking Docker installation..." -ForegroundColor Yellow
$dockerInstalled = Get-Command docker -ErrorAction SilentlyContinue

if (-not $dockerInstalled) {
    Write-Host "✗ Docker is not installed" -ForegroundColor Red
    Write-Host "  Docker is required for test execution" -ForegroundColor Yellow
    Write-Host "  Please install Docker Desktop from: https://www.docker.com/products/docker-desktop" -ForegroundColor Yellow
} else {
    Write-Host "✓ Docker is installed" -ForegroundColor Green
    
    # Check if Docker is running
    try {
        docker ps | Out-Null
        Write-Host "✓ Docker is running" -ForegroundColor Green
        
        # Build test runner image
        Write-Host "`nBuilding test runner image..." -ForegroundColor Yellow
        Set-Location "$PSScriptRoot\..\backend"
        docker build -t codemind-test-runner:latest -f Dockerfile.test-runner . | Out-Null
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✓ Test runner image built" -ForegroundColor Green
        } else {
            Write-Host "✗ Failed to build test runner image" -ForegroundColor Red
        }
    } catch {
        Write-Host "✗ Docker is not running" -ForegroundColor Red
        Write-Host "  Please start Docker Desktop" -ForegroundColor Yellow
    }
}

# Check Python environment
Write-Host "`nChecking Python environment..." -ForegroundColor Yellow
Set-Location "$PSScriptRoot\..\backend"

if (Test-Path ".venv") {
    Write-Host "✓ Virtual environment exists" -ForegroundColor Green
    
    Write-Host "  Installing AI dependencies..." -ForegroundColor Yellow
    .\.venv\Scripts\python.exe -m pip install -q -r requirements.txt
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ Dependencies installed" -ForegroundColor Green
    } else {
        Write-Host "✗ Failed to install dependencies" -ForegroundColor Red
    }
} else {
    Write-Host "✗ Virtual environment not found" -ForegroundColor Red
    Write-Host "  Creating virtual environment..." -ForegroundColor Yellow
    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt
    Write-Host "✓ Virtual environment created and dependencies installed" -ForegroundColor Green
}

# Run database migrations
Write-Host "`nRunning database migrations..." -ForegroundColor Yellow
.\.venv\Scripts\python.exe -m alembic upgrade head

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Database migrations applied" -ForegroundColor Green
} else {
    Write-Host "⚠ Database migrations failed (check DATABASE_URL in .env)" -ForegroundColor Yellow
}

# Run AI feature tests
Write-Host "`nTesting AI features..." -ForegroundColor Yellow
Set-Location "$PSScriptRoot\.."
..\backend\.venv\Scripts\python.exe scripts\test_ai_features.py

Write-Host "`n" + "=" * 60
Write-Host "Setup Complete!" -ForegroundColor Cyan
Write-Host "=" * 60

Write-Host "`nNext steps:" -ForegroundColor Yellow
Write-Host "  1. Ensure your .env file is configured with DATABASE_URL"
Write-Host "  2. Start the backend: cd backend && python main.py"
Write-Host "  3. Start the frontend: cd frontend && npm run dev"
Write-Host "  4. Visit http://localhost:3000"
Write-Host "`nFor detailed setup instructions, see: docs/ai-setup.md" -ForegroundColor Cyan

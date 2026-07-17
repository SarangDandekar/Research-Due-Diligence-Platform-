# Run from project root: .\setup.cmd
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Backend = Join-Path $Root "backend"
$VenvPython = Join-Path $Backend "venv\Scripts\python.exe"

Write-Host "=== Research Platform Setup ===" -ForegroundColor Cyan

# Prefer Python 3.12 for CrewAI compatibility
$py312 = Get-Command py -ErrorAction SilentlyContinue
if ($py312) {
    $version = py -3.12 --version 2>&1
    Write-Host "Using Python 3.12: $version" -ForegroundColor Green
} else {
    Write-Host "WARNING: py -3.12 not found. CrewAI requires Python 3.10-3.13." -ForegroundColor Yellow
}

$envFile = Join-Path $Root ".env"
$envExample = Join-Path $Root ".env.example"
if (-not (Test-Path $envFile)) {
    Copy-Item $envExample $envFile
    Write-Host "Created .env from .env.example - add your API keys!" -ForegroundColor Yellow
} else {
    Write-Host ".env already exists"
}

Write-Host ""
Write-Host "Creating Python 3.12 virtual environment..." -ForegroundColor Cyan
Set-Location $Backend
if (-not (Test-Path $VenvPython)) {
    py -3.12 -m venv venv
}
& $VenvPython -m pip install --upgrade pip
& $VenvPython -m pip install -r requirements.txt

Write-Host ""
Write-Host "Installing frontend dependencies..." -ForegroundColor Cyan
Set-Location (Join-Path $Root "frontend")
npm install

Set-Location $Root
Write-Host ""
Write-Host "Setup complete! Next steps:" -ForegroundColor Green
Write-Host "  1. Edit .env and add OPENAI_API_KEY + TAVILY_API_KEY"
Write-Host "  2. Open 3 terminals and run:"
Write-Host "     .\start-backend.cmd"
Write-Host "     .\start-mcp.cmd"
Write-Host "     .\start-frontend.cmd"

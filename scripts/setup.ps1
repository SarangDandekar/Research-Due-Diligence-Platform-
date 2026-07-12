# Run from project root: .\setup.cmd
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot

Write-Host "=== Research Platform Setup ===" -ForegroundColor Cyan

$pythonVersion = python --version 2>&1
Write-Host "Python: $pythonVersion"

$envFile = Join-Path $Root ".env"
$envExample = Join-Path $Root ".env.example"
if (-not (Test-Path $envFile)) {
    Copy-Item $envExample $envFile
    Write-Host "Created .env from .env.example - add your API keys!" -ForegroundColor Yellow
} else {
    Write-Host ".env already exists"
}

Write-Host ""
Write-Host "Installing backend dependencies..." -ForegroundColor Cyan
Set-Location (Join-Path $Root "backend")
pip install -r requirements.txt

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

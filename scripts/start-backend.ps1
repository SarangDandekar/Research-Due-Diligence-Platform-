# Terminal 1 — Backend API (port 8000)
$Root = Split-Path -Parent $PSScriptRoot
Set-Location (Join-Path $Root "backend")

# Load .env from project root
$envPath = Join-Path $Root ".env"
if (Test-Path $envPath) {
    Get-Content $envPath | ForEach-Object {
        if ($_ -match '^\s*([^#][^=]+)=(.*)$') {
            [System.Environment]::SetEnvironmentVariable($matches[1].Trim(), $matches[2].Trim(), "Process")
        }
    }
}

Write-Host "Starting Backend on http://localhost:8000" -ForegroundColor Green
python -m uvicorn app.main:app --reload --port 8000

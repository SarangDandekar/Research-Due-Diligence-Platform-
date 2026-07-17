# Terminal 1 — Backend API (port 8000)
$Root = Split-Path -Parent $PSScriptRoot
$Backend = Join-Path $Root "backend"
Set-Location $Backend

$VenvPython = Join-Path $Backend "venv\Scripts\python.exe"
if (-not (Test-Path $VenvPython)) {
    Write-Host "Virtual env not found. Run .\setup.cmd first." -ForegroundColor Red
    exit 1
}

$envPath = Join-Path $Root ".env"
if (Test-Path $envPath) {
    Get-Content $envPath | ForEach-Object {
        if ($_ -match '^\s*([^#][^=]+)=(.*)$') {
            [System.Environment]::SetEnvironmentVariable($matches[1].Trim(), $matches[2].Trim(), "Process")
        }
    }
}

Write-Host "Starting Backend (Python 3.12 + CrewAI) on http://localhost:8000" -ForegroundColor Green
& $VenvPython -m uvicorn app.main:app --reload --port 8000

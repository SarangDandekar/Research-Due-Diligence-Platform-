# Terminal 2 — MCP Server (port 8001)
$Root = Split-Path -Parent $PSScriptRoot
$Backend = Join-Path $Root "backend"
Set-Location (Join-Path $Root "mcp_server")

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

$env:PYTHONPATH = $Backend
Write-Host "Starting MCP Server on http://localhost:8001" -ForegroundColor Green
& $VenvPython -m uvicorn server:mcp_app --reload --port 8001

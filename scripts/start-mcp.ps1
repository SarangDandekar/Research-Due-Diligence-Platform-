# Terminal 2 — MCP Server (port 8001)
$Root = Split-Path -Parent $PSScriptRoot
Set-Location (Join-Path $Root "mcp_server")

$envPath = Join-Path $Root ".env"
if (Test-Path $envPath) {
    Get-Content $envPath | ForEach-Object {
        if ($_ -match '^\s*([^#][^=]+)=(.*)$') {
            [System.Environment]::SetEnvironmentVariable($matches[1].Trim(), $matches[2].Trim(), "Process")
        }
    }
}

$env:PYTHONPATH = Join-Path $Root "backend"
Write-Host "Starting MCP Server on http://localhost:8001" -ForegroundColor Green
python -m uvicorn server:mcp_app --reload --port 8001

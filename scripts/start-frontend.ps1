# Terminal 3 — React Frontend (port 5173)
$Root = Split-Path -Parent $PSScriptRoot
Set-Location (Join-Path $Root "frontend")

Write-Host "Starting Frontend on http://localhost:5173" -ForegroundColor Green
npm run dev

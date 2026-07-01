# BikeBid Local Setup Script for Windows
# Run from project root: .\scripts\setup-local.ps1

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$BackendDir = Join-Path $ProjectRoot "backend"
$FrontendDir = Join-Path $ProjectRoot "frontend"

Write-Host "`n=== BikeBid Local Setup ===" -ForegroundColor Cyan

# Check Docker
$dockerCmd = Get-Command docker -ErrorAction SilentlyContinue
if ($dockerCmd) {
    Write-Host "[OK] Docker found: $($dockerCmd.Source)" -ForegroundColor Green
} else {
    Write-Host "[!] Docker not found in PATH." -ForegroundColor Yellow
    Write-Host "    Install Docker Desktop: https://www.docker.com/products/docker-desktop/" -ForegroundColor Yellow
    Write-Host "    Then restart your terminal and run: docker-compose up --build" -ForegroundColor Yellow
}

# Check PostgreSQL
$pgService = Get-Service -Name "*postgres*" -ErrorAction SilentlyContinue | Where-Object { $_.Status -eq "Running" } | Select-Object -First 1
if ($pgService) {
    Write-Host "[OK] PostgreSQL service running: $($pgService.Name)" -ForegroundColor Green

    $pgConf = Get-ChildItem "C:\Program Files\PostgreSQL\*\data\postgresql.conf" -ErrorAction SilentlyContinue |
        Where-Object { (Get-Content $_.FullName | Select-String "^port\s*=\s*(\d+)" | ForEach-Object { $_.Matches.Groups[1].Value }) } |
        Select-Object -First 1

    if ($pgConf) {
        $port = (Get-Content $pgConf.FullName | Select-String "^port\s*=\s*(\d+)").Matches.Groups[1].Value
        Write-Host "    Port: $port (NOT the default 5432 on your machine)" -ForegroundColor Yellow
    }
} else {
    Write-Host "[!] No running PostgreSQL service found." -ForegroundColor Yellow
}

Write-Host "`n--- Setting up backend ---" -ForegroundColor Cyan
Set-Location $BackendDir
$env:PYTHONPATH = "."
pip install -r requirements.txt -q

# Seed database (works with SQLite .env)
python scripts/seed.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "[!] Seed failed. Check DATABASE_URL in backend/.env" -ForegroundColor Red
}

Write-Host "`n--- Setting up frontend ---" -ForegroundColor Cyan
Set-Location $FrontendDir
if (-not (Test-Path "node_modules")) {
    npm install
}

Write-Host "`n=== Setup Complete ===" -ForegroundColor Green
Write-Host ""
Write-Host "Start the app (two terminals):" -ForegroundColor White
Write-Host "  Terminal 1: cd backend && uvicorn app.main:app --reload" -ForegroundColor Gray
Write-Host "  Terminal 2: cd frontend && npm run dev" -ForegroundColor Gray
Write-Host ""
Write-Host "Open: http://localhost:5173" -ForegroundColor Cyan
Write-Host "API:  http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "Demo login: john@example.com / Buyer123!" -ForegroundColor White

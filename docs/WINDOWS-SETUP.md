# Windows Setup Guide

## Your Current Situation

| Component | Status |
|-----------|--------|
| Docker | Not installed / not in PATH |
| PostgreSQL 18 | Running on **port 5433** (not 5432) |
| PostgreSQL password | Unknown (not `postgres`) |

## Option A: Run Now (SQLite - No Docker/Postgres needed)

Already configured in `backend/.env`:

```
DATABASE_URL=sqlite:///./bike_auction.db
```

```powershell
cd C:\Users\HP\bike-auction-platform

# One-time setup
.\scripts\setup-local.ps1

# Terminal 1 - Backend
cd backend
$env:PYTHONPATH="."
uvicorn app.main:app --reload

# Terminal 2 - Frontend
cd frontend
npm run dev
```

Open http://localhost:5173

---

## Option B: Fix PostgreSQL (Recommended for production-like dev)

### Step 1: Find your port
Your PostgreSQL 18 uses **port 5433** (check `C:\Program Files\PostgreSQL\18\data\postgresql.conf`).

### Step 2: Reset password (if forgotten)

1. Open **Services** (`Win+R` → `services.msc`)
2. Stop **postgresql-x64-18**
3. Edit `C:\Program Files\PostgreSQL\18\data\pg_hba.conf`
4. Change this line:
   ```
   host    all    all    127.0.0.1/32    scram-sha-256
   ```
   To:
   ```
   host    all    all    127.0.0.1/32    trust
   ```
5. Start the PostgreSQL service
6. Run:
   ```powershell
   & "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -p 5433 -c "ALTER USER postgres PASSWORD 'postgres';"
   ```
7. Revert `pg_hba.conf` back to `scram-sha-256`
8. Restart PostgreSQL service

### Step 3: Create database

```powershell
$env:PGPASSWORD='postgres'
& "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -p 5433 -c "CREATE DATABASE bike_auction;"
```

### Step 4: Update `backend/.env`

```
DATABASE_URL=postgresql://postgres:postgres@localhost:5433/bike_auction
```

### Step 5: Migrate and seed

```powershell
cd backend
$env:PYTHONPATH="."
alembic upgrade head
python scripts/seed.py
```

---

## Option C: Install Docker Desktop

1. Download: https://www.docker.com/products/docker-desktop/
2. Install and restart your PC
3. Open Docker Desktop and wait until it says "Running"
4. Run:
   ```powershell
   cd C:\Users\HP\bike-auction-platform
   docker-compose up --build
   docker-compose exec backend python scripts/seed.py
   ```

Docker Compose uses its own PostgreSQL container on port 5432 — no local Postgres needed.

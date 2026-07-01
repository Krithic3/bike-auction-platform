# Deployment Guide

## Environment Variables

Copy `.env.example` to `.env` and configure:

| Variable | Description | Required |
|----------|-------------|----------|
| `SECRET_KEY` | JWT signing key (use strong random value) | Yes |
| `DATABASE_URL` | PostgreSQL connection string | Yes |
| `CORS_ORIGINS` | Comma-separated allowed origins | Yes |
| `VITE_API_URL` | Backend API URL for frontend | Yes |
| `VITE_WS_URL` | WebSocket URL for frontend | Yes |

## Docker Compose (Recommended for Development)

```bash
docker-compose up --build -d
docker-compose exec backend python /app/../scripts/seed.py
```

Services:
- `db` - PostgreSQL 16 on port 5432
- `backend` - FastAPI on port 8000
- `frontend` - Vite dev server on port 5173

## Frontend - Vercel

1. Connect your GitHub repository to Vercel
2. Set root directory to `frontend`
3. Configure environment variables:
   - `VITE_API_URL` = your backend URL + `/api/v1`
   - `VITE_WS_URL` = your backend WebSocket URL
4. Deploy (uses `vercel.json` for SPA routing)

```bash
# Or deploy via CLI
cd frontend
npx vercel --prod
```

## Backend - Railway

1. Create a new Railway project
2. Add PostgreSQL plugin
3. Deploy from GitHub with `railway.toml` configuration
4. Set environment variables:
   - `SECRET_KEY`
   - `DATABASE_URL` (auto-set by PostgreSQL plugin)
   - `CORS_ORIGINS` (your Vercel frontend URL)

## Backend - Render

1. Create a Web Service from the repository
2. Set build command: `pip install -r backend/requirements.txt`
3. Set start command: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Add PostgreSQL database
5. Configure environment variables

## Database Migrations

```bash
# Run migrations
cd backend
alembic upgrade head

# Create new migration
alembic revision --autogenerate -m "description"
```

## Seed Data

```bash
python scripts/seed.py
```

## Production Checklist

- [ ] Set strong `SECRET_KEY`
- [ ] Configure production `DATABASE_URL`
- [ ] Set `ENVIRONMENT=production`
- [ ] Configure `CORS_ORIGINS` to production frontend URL
- [ ] Enable HTTPS
- [ ] Run database migrations
- [ ] Seed or migrate production data
- [ ] Verify health endpoint: `GET /health`
- [ ] Test WebSocket connectivity
- [ ] Configure monitoring/alerting

## Health Check

```
GET /health
```

Response:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "environment": "production"
}
```

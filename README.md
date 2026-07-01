# BikeBid - Bike Auction Platform

A production-grade full-stack web application for live motorcycle auctions with real-time bidding, secure authentication, and admin management.

## Features

- **Live Auctions** - Multiple simultaneous auctions with real-time WebSocket bidding
- **User Authentication** - JWT with refresh tokens, role-based access (Buyer/Admin)
- **Buyer Dashboard** - Live/upcoming/completed auctions, watchlist, bid history, profile
- **Admin Dashboard** - Create/manage auctions and bikes, user management, analytics
- **Modern UI** - React + Tailwind CSS + shadcn/ui with dark mode and animations
- **Production Ready** - Docker, CI/CD, structured logging, health checks, rate limiting

## Tech Stack

| Layer | Technologies |
|-------|-------------|
| Frontend | React, Vite, Tailwind CSS, shadcn/ui, React Query, Socket.IO, Framer Motion |
| Backend | FastAPI, SQLAlchemy, Alembic, PostgreSQL, JWT, WebSockets |
| Infrastructure | Docker, Docker Compose, GitHub Actions |
| Testing | Pytest, Playwright |

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Node.js 20+ (for local frontend dev)
- Python 3.12+ (for local backend dev)

### With Docker Compose

```bash
# Clone and start all services
docker-compose up --build

# Seed the database (in another terminal)
docker-compose exec backend python /app/../scripts/seed.py
```

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Local Development

```bash
# Backend
cd backend
pip install -r requirements.txt
cp ../.env.example .env
# Start PostgreSQL locally or use Docker for db only
alembic upgrade head
python ../scripts/seed.py
uvicorn app.main:app --reload

# Frontend
cd frontend
npm install
cp ../.env.example .env
npm run dev
```

## Demo Accounts

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@bikeauction.com | Admin123! |
| Buyer | john@example.com | Buyer123! |

## Project Structure

```
bike-auction-platform/
├── frontend/          # React + Vite application
├── backend/           # FastAPI application
├── docs/              # Architecture & deployment docs
├── docker/            # Docker utilities
├── scripts/           # Seed & utility scripts
└── .github/workflows/ # CI/CD pipelines
```

## API Documentation

Interactive Swagger docs available at `/docs` when the backend is running.

See [docs/API.md](docs/API.md) for endpoint reference.

## Testing

```bash
# Backend tests
cd backend && pytest -v

# Frontend E2E tests
cd frontend && npm run test:e2e
```

## Deployment

- **Frontend**: Deploy to Vercel (see `frontend/vercel.json`)
- **Backend**: Deploy to Railway or Render (see `railway.toml`)

See [docs/Deployment.md](docs/Deployment.md) for detailed instructions.

## Documentation

- [Architecture](docs/Architecture.md) - System design and diagrams
- [API Reference](docs/API.md) - REST API endpoints
- [Deployment](docs/Deployment.md) - Production deployment guide
- [Assumptions](docs/ASSUMPTIONS.md) - Design decisions and trade-offs

## License

MIT

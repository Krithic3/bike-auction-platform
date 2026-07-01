# Docker utilities

This directory contains additional Docker-related configuration.

The main `docker-compose.yml` is in the project root.

## Commands

```bash
# Start all services
docker-compose up --build

# Run migrations
docker-compose exec backend alembic upgrade head

# Seed database
docker-compose exec backend python scripts/seed.py

# View logs
docker-compose logs -f backend
```

# Architecture

## System Overview

```mermaid
graph TB
    subgraph Client
        FE[React Frontend]
        WS[Socket.IO Client]
    end

    subgraph Server
        API[FastAPI REST API]
        SIO[Socket.IO Server]
        AE[Auction Engine Scheduler]
    end

    subgraph Data
        PG[(PostgreSQL)]
    end

    FE -->|HTTP/REST| API
    FE -->|WebSocket| WS
    WS --> SIO
    API --> PG
    SIO --> PG
    AE --> PG
    AE -->|Broadcast| SIO
```

## Folder Structure

### Backend

```
backend/
├── app/
│   ├── main.py              # Application entry point
│   ├── config.py            # Settings & environment
│   ├── database.py          # SQLAlchemy setup
│   ├── models/              # Database models
│   ├── schemas/             # Pydantic schemas
│   ├── routers/v1/          # API route handlers
│   ├── services/            # Business logic
│   ├── middleware/          # Security headers, logging
│   ├── utils/               # Auth, helpers, logging
│   └── websocket/           # Socket.IO manager
├── alembic/                 # Database migrations
└── tests/                   # Pytest test suite
```

### Frontend

```
frontend/
├── src/
│   ├── components/          # UI & layout components
│   ├── pages/               # Route pages
│   ├── hooks/               # Custom React hooks
│   ├── context/             # Auth & theme providers
│   ├── lib/                 # API client & utilities
│   └── services/            # API service modules
└── e2e/                     # Playwright tests
```

## Database Design

```mermaid
erDiagram
    USERS ||--o{ BIDS : places
    USERS ||--o{ WATCHLIST : has
    USERS ||--o{ AUDIT_LOGS : generates
    BIKES ||--o{ AUCTIONS : listed_in
    AUCTIONS ||--o{ BIDS : receives
    AUCTIONS ||--o{ WATCHLIST : watched_in
    USERS ||--o| AUCTIONS : wins

    USERS {
        int id PK
        string email UK
        string username UK
        string hashed_password
        enum role
        boolean is_active
    }

    BIKES {
        int id PK
        string make
        string model
        int year
        int mileage
        int engine_cc
        text images
    }

    AUCTIONS {
        int id PK
        int bike_id FK
        float starting_price
        float current_bid
        float reserve_price
        enum status
        datetime start_time
        datetime end_time
        int winner_id FK
    }

    BIDS {
        int id PK
        int auction_id FK
        int user_id FK
        float amount
        boolean is_winning
    }
```

## API Flow

```mermaid
sequenceDiagram
    participant C as Client
    participant A as FastAPI
    participant S as BidService
    participant D as Database
    participant W as WebSocket

    C->>A: POST /bids/auctions/{id}
    A->>A: Validate JWT
    A->>S: place_bid()
    S->>D: Lock auction row
    S->>S: Validate amount & status
    S->>D: Insert bid, update auction
    S->>W: Broadcast bid_update
    W-->>C: Real-time update
    S-->>A: Bid response
    A-->>C: 200 OK
```

## Auction Flow

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Scheduled: Admin creates
    Scheduled --> Live: Start time reached / Admin starts
    Live --> Completed: End time reached / Admin ends
    Live --> Completed: Scheduler auto-closes
    Scheduled --> Cancelled: Admin cancels
    Completed --> [*]: Winner determined
```

### Bid Validation Rules

1. Auction must be in `live` status
2. Auction must not be past `end_time`
3. Bid amount must be >= current_bid + min_bid_increment
4. User must be authenticated
5. Previous winning bid is marked `is_winning=false`

### Winner Determination

- On auction end, highest bid wins if reserve price is met
- If reserve not met, no winner is assigned

## Scalability Considerations

| Concern | Current Approach | Scale Path |
|---------|-----------------|------------|
| WebSocket | Single server Socket.IO | Redis adapter for multi-instance |
| Database | PostgreSQL with connection pooling | Read replicas for queries |
| Auction scheduler | In-process asyncio loop | Celery/APScheduler with distributed lock |
| Static assets | Vercel CDN | Already CDN-backed |
| Rate limiting | In-memory (slowapi) | Redis-backed rate limiter |

## Trade-offs

1. **Socket.IO over raw WebSockets** - Better browser compatibility and reconnection, slightly more overhead
2. **Monolithic backend** - Simpler deployment; can split auction engine to microservice later
3. **JWT stateless auth** - Scales horizontally; token revocation requires blocklist or short expiry
4. **SQLite for tests** - Fast test execution; PostgreSQL used in production for enum support
5. **In-process scheduler** - Adequate for moderate load; migrate to job queue for high volume

## Security

- JWT authentication with refresh token rotation
- bcrypt password hashing
- CORS configuration
- Rate limiting on auth endpoints
- Security headers middleware
- Input validation via Pydantic
- SQL injection prevention via SQLAlchemy ORM
- Audit logging for sensitive operations

## Observability

- Structured JSON logging with request IDs
- Health check endpoint (`/health`)
- Global exception handler
- Audit log table for compliance
- FastAPI automatic OpenAPI documentation

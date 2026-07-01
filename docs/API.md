# API Reference

Base URL: `/api/v1`

All responses follow this format:

```json
{
  "success": true,
  "message": "Success",
  "data": {},
  "meta": { "page": 1, "page_size": 20, "total": 100, "total_pages": 5 }
}
```

## Authentication

### POST /auth/register
Register a new buyer account.

**Body:** `{ "email", "username", "password", "full_name?" }`

### POST /auth/login
Authenticate and receive tokens.

**Body:** `{ "email", "password" }`
**Response:** `{ "access_token", "refresh_token", "token_type" }`

### POST /auth/refresh
Refresh access token.

**Body:** `{ "refresh_token" }`

### POST /auth/forgot-password
Request password reset (UI flow).

**Body:** `{ "email" }`

### GET /auth/me
Get current authenticated user. Requires Bearer token.

## Users

### GET /users/me
Get profile. Requires auth.

### PUT /users/me
Update profile. Requires auth.

### GET /users
List all users (admin only). Supports pagination, search, sorting.

### PUT /users/{id}
Update user role/status (admin only).

## Bikes

### GET /bikes
List bikes. Supports pagination, search, sorting.

### GET /bikes/{id}
Get bike details.

### POST /bikes
Create bike (admin only).

### PUT /bikes/{id}
Update bike (admin only).

### DELETE /bikes/{id}
Delete bike (admin only).

## Auctions

### GET /auctions/stats
Public platform statistics.

### GET /auctions/analytics
Admin analytics dashboard data.

### GET /auctions
List auctions. Query params: `status`, `search`, `page`, `page_size`, `sort_by`, `sort_order`.

### GET /auctions/{id}
Get auction with bike details.

### POST /auctions
Create auction (admin only).

### PUT /auctions/{id}
Update auction (admin only).

### DELETE /auctions/{id}
Delete auction (admin only).

### POST /auctions/{id}/start
Start auction (admin only).

### POST /auctions/{id}/end
End auction and determine winner (admin only).

## Bids

### POST /bids/auctions/{auction_id}
Place a bid. Requires auth.

**Body:** `{ "amount" }`

### GET /bids/auctions/{auction_id}/history
Get bid history for an auction.

### GET /bids/auctions/{auction_id}/highest
Get current highest bid.

### GET /bids/my-bids
Get authenticated user's bid history.

## Watchlist

### GET /watchlist
Get user's watchlist. Requires auth.

### POST /watchlist
Add auction to watchlist. Requires auth.

**Body:** `{ "auction_id" }`

### DELETE /watchlist/{auction_id}
Remove from watchlist. Requires auth.

## WebSocket Events

Connect to `/ws` with optional `token` in auth or query string.

### Client → Server
- `join_auction` - `{ "auction_id": 1 }`
- `leave_auction` - `{ "auction_id": 1 }`

### Server → Client
- `bid_update` - New bid placed
- `auction_update` - Auction status changed
- `joined` - Confirmation of room join

## Health

### GET /health
Service health check (no auth required).

## Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `invalid_credentials` | 401 | Wrong email/password |
| `not_found` | 404 | Resource not found |
| `bid_too_low` | 400 | Bid below minimum |
| `not_live` | 400 | Auction not active |
| `auction_ended` | 400 | Past end time |
| `forbidden` | 403 | Insufficient permissions |

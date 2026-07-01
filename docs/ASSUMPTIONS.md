# Assumptions & Design Decisions

## Business Assumptions

1. **Currency** - All prices are in USD
2. **Bid increments** - Default minimum increment is $100, configurable per auction
3. **Reserve price** - Optional; if not met, no winner is declared
4. **User roles** - Two roles: `buyer` (default) and `admin`
5. **Registration** - Open registration creates buyer accounts only; admins are seeded
6. **Payment** - Out of scope; platform handles bidding only, not payment processing
7. **Bike images** - Stored as URLs (JSON array), not file uploads
8. **Forgot password** - UI implemented; email delivery not configured (logs audit event)

## Technical Assumptions

1. **Single region deployment** - No multi-region considerations in v1
2. **PostgreSQL** - Required for production; SQLite used only in unit tests
3. **WebSocket transport** - Socket.IO with polling fallback for reliability
4. **Token expiry** - Access tokens: 30 min, Refresh tokens: 7 days
5. **Auction scheduler** - Runs every 5 seconds in-process
6. **Pagination** - Default 20 items, max 100 per page
7. **Rate limiting** - 100 requests/minute global; stricter on auth endpoints

## Intentional Scope Limits

| Feature | Status | Rationale |
|---------|--------|-----------|
| Email notifications | Not implemented | Requires email service integration |
| File upload for images | Not implemented | Uses URL-based images for simplicity |
| Payment processing | Not implemented | Focus on auction mechanics |
| Multi-language | Not implemented | English only for v1 |
| Mobile app | Not implemented | Responsive web covers mobile |
| Bid proxy/auto-bid | Not implemented | Manual bidding only in v1 |

## Trade-offs Made

### Chose simplicity over complexity
- Monolithic backend vs microservices
- In-process scheduler vs distributed job queue
- URL images vs S3 upload pipeline

### Chose developer experience
- FastAPI auto-docs
- Docker Compose for one-command setup
- Comprehensive seed data

### Chose security basics
- JWT with refresh tokens
- bcrypt hashing
- Rate limiting and CORS
- No OAuth/social login (can be added later)

## Future Enhancements

1. Redis for WebSocket scaling and rate limiting
2. Email service integration (SendGrid/SES)
3. S3 image upload with presigned URLs
4. Bid proxy/maximum bid system
5. Payment escrow integration
6. Push notifications
7. Advanced search with Elasticsearch
8. Admin audit log viewer UI

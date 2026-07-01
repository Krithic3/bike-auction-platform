import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from starlette.middleware.base import BaseHTTPMiddleware

from app.config import get_settings
from app.database import Base, SessionLocal, engine

# IMPORTANT: Import all models before create_all()
from app.models.user import User
from app.models.bike import Bike
from app.models.auction import Auction
from app.models.bid import Bid
from app.models.watchlist import Watchlist
from app.models.audit_log import AuditLog

from app.middleware.security import SecurityHeadersMiddleware
from app.routers.v1 import api_router
from app.services.auction_service import AuctionService
from app.utils.logging import (
    generate_request_id,
    get_logger,
    request_id_ctx,
    setup_logging,
)
from app.websocket.manager import sio, socket_app

settings = get_settings()
setup_logging(settings.LOG_LEVEL)
logger = get_logger(__name__)

limiter = Limiter(key_func=get_remote_address)

auction_scheduler_task = None


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get("X-Request-ID", generate_request_id())
        request_id_ctx.set(request_id)
        request.state.request_id = request_id

        logger.info(f"{request.method} {request.url.path}")

        response = await call_next(request)

        response.headers["X-Request-ID"] = request_id
        return response


async def auction_scheduler():
    auction_service = AuctionService()

    while True:
        try:
            db = SessionLocal()

            try:
                activated = auction_service.activate_scheduled_auctions(db)
                closed = auction_service.process_expired_auctions(db)

                for auction_id in activated + closed:
                    auction = auction_service.get_auction(db, auction_id)

                    if auction:
                        await sio.emit(
                            "auction_update",
                            {
                                "type": "status_change",
                                "auction_id": auction_id,
                                "status": auction.status.value,
                                "current_bid": auction.current_bid,
                                "winner_id": auction.winner_id,
                            },
                            room=f"auction_{auction_id}",
                        )
            finally:
                db.close()

        except Exception as exc:
            logger.exception(f"Auction scheduler error: {exc}")

        await asyncio.sleep(5)


@asynccontextmanager
async def lifespan(app: FastAPI):
    global auction_scheduler_task

    # ALWAYS create database tables
    Base.metadata.create_all(bind=engine)

    # Start scheduler
    auction_scheduler_task = asyncio.create_task(auction_scheduler())

    logger.info("Application started")

    yield

    if auction_scheduler_task:
        auction_scheduler_task.cancel()

        try:
            await auction_scheduler_task
        except asyncio.CancelledError:
            pass

    logger.info("Application shutdown")


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    app.state.limiter = limiter
    app.add_exception_handler(
        RateLimitExceeded,
        _rate_limit_exceeded_handler,
    )

    app.add_middleware(SecurityHeadersMiddleware)

    app.add_middleware(RequestLoggingMiddleware)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    from app.utils.helpers import AppException

    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "message": exc.detail,
                "error": {
                    "code": exc.code,
                    "message": exc.detail,
                    "details": exc.details,
                },
            },
        )

    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        logger.exception(f"Unhandled exception: {exc}")

        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "Internal server error",
                "error": {
                    "code": "internal_error",
                    "message": str(exc)
                    if settings.DEBUG
                    else "An error occurred",
                },
            },
        )

    @app.get("/health")
    async def health():
        return {
            "status": "healthy",
            "version": settings.APP_VERSION,
            "environment": settings.ENVIRONMENT,
        }

    app.include_router(api_router, prefix=settings.API_V1_PREFIX)

    app.mount("/ws", socket_app)

    return app


app = create_app()
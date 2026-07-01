from fastapi import APIRouter

from app.routers.v1 import auctions, auth, bids, bikes, users, watchlist

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(bikes.router, prefix="/bikes", tags=["Bikes"])
api_router.include_router(auctions.router, prefix="/auctions", tags=["Auctions"])
api_router.include_router(bids.router, prefix="/bids", tags=["Bids"])
api_router.include_router(watchlist.router, prefix="/watchlist", tags=["Watchlist"])

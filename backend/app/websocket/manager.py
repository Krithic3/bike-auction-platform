import socketio

from app.config import get_settings
from app.database import SessionLocal
from app.utils.security import decode_token

settings = get_settings()

sio = socketio.AsyncServer(
    async_mode="asgi",
    cors_allowed_origins=settings.cors_origins_list,
    logger=False,
    engineio_logger=False,
)

socket_app = socketio.ASGIApp(sio, socketio_path="")


@sio.event
async def connect(sid, environ, auth=None):
    token = None
    if auth and isinstance(auth, dict):
        token = auth.get("token")
    if not token:
        query = environ.get("QUERY_STRING", "")
        for part in query.split("&"):
            if part.startswith("token="):
                token = part.split("=", 1)[1]
                break
    if token:
        try:
            payload = decode_token(token)
            await sio.save_session(sid, {"user_id": int(payload.get("sub"))})
        except (ValueError, TypeError):
            pass
    return True


@sio.event
async def disconnect(sid):
    pass


@sio.event
async def join_auction(sid, data):
    auction_id = data.get("auction_id") if isinstance(data, dict) else data
    if auction_id:
        await sio.enter_room(sid, f"auction_{auction_id}")
        await sio.emit("joined", {"auction_id": auction_id}, to=sid)


@sio.event
async def leave_auction(sid, data):
    auction_id = data.get("auction_id") if isinstance(data, dict) else data
    if auction_id:
        await sio.leave_room(sid, f"auction_{auction_id}")


async def broadcast_bid_update(auction_id: int, data: dict):
    await sio.emit("bid_update", data, room=f"auction_{auction_id}")


def sync_broadcast_bid_update(auction_id: int, data: dict):
    import asyncio
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            asyncio.create_task(broadcast_bid_update(auction_id, data))
        else:
            loop.run_until_complete(broadcast_bid_update(auction_id, data))
    except RuntimeError:
        asyncio.run(broadcast_bid_update(auction_id, data))

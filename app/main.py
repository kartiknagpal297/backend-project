from fastapi import FastAPI
from app.config import settings
from app.auth import create_access_token
from app.routes.events import router as events_router

app = FastAPI(title=settings.APP_NAME)

@app.get("/")
def health():
    return {"service": settings.APP_NAME, "env": settings.ENV, "status": "ok"}

# DEV ONLY
@app.get("/dev/token")
def dev_token(client_id: str = "demo_client"):
    token = create_access_token(client_id=client_id, expires_minutes=60)
    return {"client_id": client_id, "token": token, "expires_in_minutes": 60}

app.include_router(events_router)

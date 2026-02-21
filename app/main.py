import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.activity import router as activity_router
from app.routes.devices import router as devices_router
from app.routes.evaluate import router as evaluate_router
from app.routes.health import router as health_router
from app.routes.profiles import router as profiles_router
from app.routes.rules import router as rules_router
from app.store import seed

app = FastAPI(title="Quiet Hours Manager API", version="0.1.0")


def _parse_cors_origins() -> list[str]:
    raw = os.getenv("CORS_ORIGINS", "*").strip()
    if raw == "*":
        return ["*"]
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


cors_origins = _parse_cors_origins()
allow_credentials = cors_origins != ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=allow_credentials,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/api")
app.include_router(profiles_router, prefix="/api")
app.include_router(rules_router, prefix="/api")
app.include_router(devices_router, prefix="/api")
app.include_router(evaluate_router, prefix="/api")
app.include_router(activity_router, prefix="/api")


@app.on_event("startup")
def on_startup() -> None:
    seed()

from fastapi import APIRouter

from app.schemas import AuditLog, Stats
from app.store import store

router = APIRouter(tags=["activity"])


@router.get("/logs", response_model=list[AuditLog])
def logs() -> list[AuditLog]:
    return store.logs


@router.get("/stats", response_model=Stats)
def stats() -> Stats:
    return store.stats

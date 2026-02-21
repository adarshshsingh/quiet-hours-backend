from uuid import uuid4

from fastapi import APIRouter, HTTPException

from app.schemas import Profile, ProfileCreate
from app.store import store

router = APIRouter(prefix="/profiles", tags=["profiles"])


@router.get("", response_model=list[Profile])
def list_profiles() -> list[Profile]:
    return list(store.profiles.values())


@router.post("", response_model=Profile)
def create_profile(payload: ProfileCreate) -> Profile:
    profile = Profile(id=f"profile_{uuid4().hex[:8]}", **payload.model_dump())
    store.profiles[profile.id] = profile
    store.log(f"Profile created: {profile.name}.")
    return profile


@router.post("/{profile_id}/activate")
def activate_profile(profile_id: str) -> dict[str, str]:
    if profile_id not in store.profiles:
        raise HTTPException(status_code=404, detail="Profile not found")

    store.previous_profile_id = store.active_profile_id
    store.active_profile_id = profile_id
    store.log(f"Manual override: profile {profile_id} activated.")
    return {"active_profile_id": store.active_profile_id}

from fastapi import APIRouter, HTTPException

from app.schemas import Device
from app.store import store

router = APIRouter(prefix="/devices", tags=["devices"])


@router.get("", response_model=list[Device])
def list_devices() -> list[Device]:
    return list(store.devices.values())


@router.patch("/{device_id}/connectivity", response_model=Device)
def toggle_connectivity(device_id: str) -> Device:
    if device_id not in store.devices:
        raise HTTPException(status_code=404, detail="Device not found")

    device = store.devices[device_id]
    device.online = not device.online
    if not device.online:
        device.status = "Offline"
    store.log(f"Device {device.name} connectivity toggled to {device.online}.")
    return device

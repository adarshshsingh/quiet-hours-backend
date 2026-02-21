from app.schemas import ContextState, EvaluationResponse
from app.store import store


PRIORITY = ["meeting", "sleep", "office"]


def _status_for_device(device_type: str, actions: dict) -> str:
    if device_type == "phone":
        return "DND On" if actions["phone_dnd"] else "Normal"
    if device_type == "desktop":
        return "Focus On" if actions["desktop_focus"] else "Notifications On"
    if device_type == "watch":
        return "Silent" if actions["phone_dnd"] else "Ring"
    if device_type == "speaker":
        return "Volume 10%" if actions["priority_only"] else "Volume 35%"
    return "Synced"


def evaluate_context(context: ContextState) -> EvaluationResponse:
    store.stats.trigger_checks += 1

    if context.uncertain:
        reason = "Fail-safe: context uncertain, no profile changes applied."
        store.log(reason, "warn")
        return EvaluationResponse(applied=False, active_profile_id=store.active_profile_id, reason=reason, retries=0)

    enabled_rules = [r for r in store.rules.values() if r.enabled]
    matches = [r for r in enabled_rules if getattr(context, r.trigger)]
    matches.sort(key=lambda r: PRIORITY.index(r.trigger))

    if not matches:
        fallback_id = store.previous_profile_id if store.previous_profile_id in store.profiles else "profile_normal"
        return apply_profile(fallback_id, "Auto-restore previous profile after context ended.", automatic=True)

    selected = matches[0]
    reason = f"Rule matched: {selected.trigger} -> {selected.profile_id}, exceptions {selected.exception_policy}."
    return apply_profile(selected.profile_id, reason, automatic=True)


def apply_profile(profile_id: str, reason: str, automatic: bool) -> EvaluationResponse:
    if profile_id not in store.profiles:
        msg = f"Profile not found: {profile_id}."
        store.log(msg, "warn")
        return EvaluationResponse(applied=False, active_profile_id=store.active_profile_id, reason=msg, retries=0)

    if store.active_profile_id != profile_id:
        store.previous_profile_id = store.active_profile_id

    store.active_profile_id = profile_id
    store.stats.successful_applies += 1
    if not automatic:
        store.stats.manual_overrides += 1

    actions = store.profiles[profile_id].actions.model_dump()
    retries = 0
    for device in store.devices.values():
        if not device.online:
            device.status = "Pending retry"
            retries += 1
            continue
        device.status = _status_for_device(device.type, actions)

    store.stats.retries += retries
    store.log(reason)
    if retries:
        store.log(f"{retries} offline device(s), retry queued.", "warn")

    return EvaluationResponse(
        applied=True,
        active_profile_id=store.active_profile_id,
        reason=reason,
        retries=retries,
    )

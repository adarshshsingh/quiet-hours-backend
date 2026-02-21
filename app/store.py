from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from uuid import uuid4

from app.schemas import AuditLog, Device, Profile, ProfileActions, Rule, Stats


@dataclass
class Store:
    active_profile_id: str = "profile_sleep"
    previous_profile_id: str = "profile_normal"
    profiles: dict[str, Profile] = field(default_factory=dict)
    rules: dict[str, Rule] = field(default_factory=dict)
    devices: dict[str, Device] = field(default_factory=dict)
    logs: list[AuditLog] = field(default_factory=list)
    stats: Stats = field(default_factory=Stats)

    def log(self, message: str, level: str = "info") -> None:
        self.logs.insert(
            0,
            AuditLog(
                id=str(uuid4()),
                level=level,
                message=message,
                timestamp=datetime.utcnow(),
            ),
        )
        self.logs[:] = self.logs[:300]


store = Store()


def seed() -> None:
    if store.profiles:
        return

    base_profiles = [
        Profile(
            id="profile_meeting",
            name="In Meeting",
            description="Mute non-urgent alerts and allow favorites.",
            actions=ProfileActions(phone_dnd=True, desktop_focus=True, priority_only=True),
        ),
        Profile(
            id="profile_office",
            name="In Office",
            description="Silence social notifications during office hours.",
            actions=ProfileActions(phone_dnd=True, desktop_focus=True, priority_only=False),
        ),
        Profile(
            id="profile_sleep",
            name="Sleep",
            description="Block all notifications except emergency contacts.",
            actions=ProfileActions(phone_dnd=True, desktop_focus=True, priority_only=True),
        ),
        Profile(
            id="profile_normal",
            name="Normal",
            description="Default mode outside quiet contexts.",
            actions=ProfileActions(phone_dnd=False, desktop_focus=False, priority_only=False),
        ),
    ]
    for p in base_profiles:
        store.profiles[p.id] = p

    base_rules = [
        Rule(id="rule_meeting", trigger="meeting", profile_id="profile_meeting", exception_policy="favorites"),
        Rule(id="rule_office", trigger="office", profile_id="profile_office", exception_policy="repeated_calls"),
        Rule(id="rule_sleep", trigger="sleep", profile_id="profile_sleep", exception_policy="family_only"),
    ]
    for r in base_rules:
        store.rules[r.id] = r

    base_devices = [
        Device(id="dev_phone", name="Android Phone", type="phone", online=True, status="DND On"),
        Device(id="dev_desktop", name="Windows Laptop", type="desktop", online=True, status="Focus On"),
        Device(id="dev_watch", name="Smart Watch", type="watch", online=True, status="Silent"),
        Device(id="dev_speaker", name="Bedroom Speaker", type="speaker", online=False, status="Offline"),
    ]
    for d in base_devices:
        store.devices[d.id] = d

    store.log("Store seeded with default profiles, rules, and devices.")

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

TriggerType = Literal["meeting", "office", "sleep"]
ExceptionType = Literal["favorites", "repeated_calls", "family_only", "none"]
DeviceType = Literal["phone", "desktop", "watch", "speaker"]


class ProfileActions(BaseModel):
    phone_dnd: bool = True
    desktop_focus: bool = True
    priority_only: bool = True


class Profile(BaseModel):
    id: str
    name: str = Field(min_length=2)
    description: str
    actions: ProfileActions


class ProfileCreate(BaseModel):
    name: str = Field(min_length=2)
    description: str
    actions: ProfileActions


class Rule(BaseModel):
    id: str
    trigger: TriggerType
    profile_id: str
    exception_policy: ExceptionType
    enabled: bool = True


class RuleCreate(BaseModel):
    trigger: TriggerType
    profile_id: str
    exception_policy: ExceptionType


class Device(BaseModel):
    id: str
    name: str
    type: DeviceType
    online: bool = True
    status: str


class ContextState(BaseModel):
    meeting: bool = False
    office: bool = False
    sleep: bool = False
    uncertain: bool = False


class EvaluationRequest(BaseModel):
    context: ContextState


class EvaluationResponse(BaseModel):
    applied: bool
    active_profile_id: str
    reason: str
    retries: int = 0


class AuditLog(BaseModel):
    id: str
    level: Literal["info", "warn"] = "info"
    message: str
    timestamp: datetime


class Stats(BaseModel):
    trigger_checks: int = 0
    successful_applies: int = 0
    retries: int = 0
    manual_overrides: int = 0

from uuid import uuid4

from fastapi import APIRouter, HTTPException

from app.schemas import Rule, RuleCreate
from app.store import store

router = APIRouter(prefix="/rules", tags=["rules"])


@router.get("", response_model=list[Rule])
def list_rules() -> list[Rule]:
    return list(store.rules.values())


@router.post("", response_model=Rule)
def create_rule(payload: RuleCreate) -> Rule:
    if payload.profile_id not in store.profiles:
        raise HTTPException(status_code=400, detail="profile_id does not exist")

    rule = Rule(id=f"rule_{uuid4().hex[:8]}", **payload.model_dump())
    store.rules[rule.id] = rule
    store.log(f"Rule added: {rule.trigger} -> {rule.profile_id} ({rule.exception_policy}).")
    return rule


@router.patch("/{rule_id}/toggle", response_model=Rule)
def toggle_rule(rule_id: str) -> Rule:
    if rule_id not in store.rules:
        raise HTTPException(status_code=404, detail="Rule not found")

    rule = store.rules[rule_id]
    rule.enabled = not rule.enabled
    store.log(f"Rule {rule_id} enabled={rule.enabled}.")
    return rule

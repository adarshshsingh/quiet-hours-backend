from fastapi import APIRouter

from app.schemas import EvaluationRequest, EvaluationResponse
from app.services.rule_engine import evaluate_context

router = APIRouter(prefix="/evaluate", tags=["evaluate"])


@router.post("", response_model=EvaluationResponse)
def evaluate(payload: EvaluationRequest) -> EvaluationResponse:
    return evaluate_context(payload.context)

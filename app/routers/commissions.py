from fastapi import APIRouter, HTTPException

from app.models.commission import (
    CommissionRequest,
    CommissionRequestCreate,
    CommissionStatus,
)
from app.services import commission_service

router = APIRouter(prefix="/commissions", tags=["commissions"])


@router.get("/status", response_model=CommissionStatus)
async def get_commission_status() -> CommissionStatus:
    """Returns whether commissions are open and how many slots remain."""
    return await commission_service.get_status()


@router.post("/requests", response_model=CommissionRequest, status_code=201)
async def create_commission_request(
    payload: CommissionRequestCreate,
) -> CommissionRequest:
    """Accepts a commission request from the website form."""
    try:
        return await commission_service.create_request(payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

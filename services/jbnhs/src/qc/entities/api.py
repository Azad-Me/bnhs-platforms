from fastapi import APIRouter, Depends, HTTPException, status

from services.common.responses import API_ERROR_RESPONSES, ApiExceptionRule, ApiResponse, handle_api_exceptions
from services.user_management.router import get_current_user
from .schemas import EntityResponse

router = APIRouter(
    prefix="/api",
    tags=["entities"],
    responses=API_ERROR_RESPONSES,
    dependencies=[Depends(get_current_user)],
)

@router.get("/get_entities", response_model=ApiResponse[EntityResponse])
@handle_api_exceptions(
    {
        Exception: ApiExceptionRule(404, lambda error: str(error)),
        Exception: ApiExceptionRule(502, lambda error: str(error)),
        Exception: ApiExceptionRule(502, lambda error: str(error)),
        Exception: ApiExceptionRule(401, lambda error: str(error)),

    }
)
async def get_entities_list():
    return
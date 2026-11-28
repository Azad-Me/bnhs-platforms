from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from services.common.db.dependencies import get_db_session
from services.common.models import User
from services.common.responses import (
    API_ERROR_RESPONSES,
    ApiExceptionRule,
    ApiResponse,
    handle_api_exceptions,
)
from services.user_management.router import get_current_user
from .service import get_entities_list, add_entities
from .schemas import EntityResponse,EntityRequestPayload
from services.common import PageNotFoundError

router = APIRouter(
    prefix="/api",
    tags=["entities"],
    responses=API_ERROR_RESPONSES,
    dependencies=[Depends(get_current_user)],
)


@router.get("/pages/{page_id}/entities", response_model=ApiResponse[EntityResponse])
@handle_api_exceptions(
    {
        PageNotFoundError: ApiExceptionRule(404, lambda error: str(error)),
    }
)
async def entities_list(
    page_id: int,
    session: AsyncSession = Depends(get_db_session),
    _: User = Depends(get_current_user),
):
    return await get_entities_list(session, page_id)

@router.post(
    "/api/pages/{page_id}/names",
    response_model=ApiResponse[EntityResponse]
)
@handle_api_exceptions(
    {
        PageNotFoundError: ApiExceptionRule(404, lambda error: str(error)),
    }
)
async def add_names(
    page_id: int,
    entity_payload: list[EntityRequestPayload],
    session: AsyncSession = Depends(get_db_session),
    _: User = Depends(get_current_user),
):
    await add_entities(
        page_id,
        session,
        entity_payload
    )
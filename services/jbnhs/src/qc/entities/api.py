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
from services.common.constant.JBNHS.access_level_enum import AccessLevel
from services.user_management.router import get_current_user, require_role
from .service import get_entities_list, add_entities, entity_review
from .schemas import EntityResponse, EntityRequestPayload,ReviewDecisionRequest
from services.common import PageNotFoundError, NoEntityList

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
        NoEntityList: ApiExceptionRule(200, lambda error: str(error)),
    }
)
async def entities_list(
    page_id: int,
    session: AsyncSession = Depends(get_db_session),
    _: User = Depends(get_current_user),
):
    data = await get_entities_list(session, page_id)
    return ApiResponse.success(data)


@router.post("/pages/{page_id}/entities", response_model=ApiResponse[EntityResponse])
@handle_api_exceptions(
    {
        PageNotFoundError: ApiExceptionRule(404, lambda error: str(error)),
    }
)
async def add_names(
    page_id: int,
    entity_payload: list[EntityRequestPayload],
    session: AsyncSession = Depends(get_db_session),
    user: User = Depends(get_current_user),
):
    await add_entities(page_id, session, entity_payload, user)


@router.post(
    "/pages/{page_id}/entities/{entity_id}/review",
    response_model=ApiResponse[EntityResponse],
)
@handle_api_exceptions(
    {
        PageNotFoundError: ApiExceptionRule(404, lambda error: str(error)),
    }
)
async def entity_review(
    page_id: int,
    entity_id: int,
    decision: ReviewDecisionRequest,
    session: AsyncSession = Depends(get_db_session),
    user: User = Depends(require_role(AccessLevel.PUBLISHER, AccessLevel.ADMIN)),
):
    await entity_review(
        page_id,
        entity_id,
        decision,
        session,
        user
    )
    return ApiResponse.success()

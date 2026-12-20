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
from .service import get_entities_list, add_entities, entity_review as review_entity
from .schemas import EntityResponse, EntityRequestPayload,ReviewDecisionRequest
from services.common import PageNotFoundError, NoEntityList, PageClaimNotFound
from pydantic import ValidationError
from services.jbnhs.utilities.assignment_utility import check_valid_assignment
from .service import submit_entities_status

router = APIRouter(
    prefix="/api",
    tags=["entities"],
    responses=API_ERROR_RESPONSES,
    dependencies=[Depends(get_current_user)],
)


@router.get("/pages/{page_id}/entities", response_model=ApiResponse)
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
    print(data)
    return ApiResponse.success(data=data)


@router.post("/pages/{page_id}/entities", response_model=ApiResponse)
@handle_api_exceptions(
    {
        PageNotFoundError: ApiExceptionRule(404, lambda error: str(error)),
        ValidationError: ApiExceptionRule(400, lambda error: str(error)),

    }
)
async def add_names(
    page_id: int,
    entity_payload: list[EntityRequestPayload],
    session: AsyncSession = Depends(get_db_session),
    user: User = Depends(get_current_user),
):  
    entity_response = []
    failed_entities = []
    for ent in entity_payload:
        try:
            r = await add_entities(session, page_id, ent, user)

            entity_response.append(ent)
        except PageNotFoundError as e:
            ent['error'] = e
            failed_entities.append(ent)
        

    return ApiResponse.success(
        data = {
            "success":entity_response,
            "failed":failed_entities
        }
    )


@router.post(
    "/pages/{page_id}/entities/{entity_id}/review",
    response_model=ApiResponse[EntityResponse],
)
@handle_api_exceptions(
    {
        PageNotFoundError: ApiExceptionRule(404, lambda error: str(error)),
    }
)
async def review_entity_endpoint(
    page_id: int,
    entity_id: int,
    decision: ReviewDecisionRequest,
    session: AsyncSession = Depends(get_db_session),
    user: User = Depends(require_role(AccessLevel.PUBLISHER, AccessLevel.ADMIN)),
):
    await review_entity(
        page_id,
        entity_id,
        decision,
        session,
        user
    )
    return ApiResponse.success()


@router.put(
    "/pages/{page_id}/entities/submit",
    response_model=ApiResponse,
)
@handle_api_exceptions(
    {
        PageNotFoundError: ApiExceptionRule(404, lambda error: str(error)),
        PageClaimNotFound: ApiExceptionRule(409, lambda error: str(error)),
    }
)
async def submit_entities(
    page_id: int,
    session: AsyncSession = Depends(get_db_session),
    user: User = Depends(get_current_user),
):
    await check_valid_assignment(session, page_id, user.id)
    await submit_entities_status(session,page_id)
    return ApiResponse.success()

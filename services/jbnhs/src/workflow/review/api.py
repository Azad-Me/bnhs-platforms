from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from .....common.constant.JBNHS.access_level_enum import AccessLevel
from .....common.db.dependencies import get_db_session
from .....common.models import User
from .....common.responses import (
    API_ERROR_RESPONSES,
    ApiExceptionRule,
    ApiResponse,
    handle_api_exceptions,
)
from .....user_management.router import get_current_user, require_role
from .schemas import PageReviewActionRead, ReturnApprovedPageRequest, ReviewDecisionRequest
from .service import (
    PageNotFoundError,
    WorkflowAccessDeniedError,
    WorkflowStateConflictError,
    decide_page_review,
    return_approved_page_to_queue,
)


router = APIRouter(
    prefix="/api",
    tags=["page workflow"],
    responses=API_ERROR_RESPONSES,
    dependencies=[Depends(require_role(AccessLevel.ADMIN, AccessLevel.PUBLISHER))],
)


@router.post("/pages/{page_id}/review", response_model=ApiResponse[PageReviewActionRead])
@handle_api_exceptions(
    {
        PageNotFoundError: ApiExceptionRule(404, lambda error: str(error)),
        WorkflowAccessDeniedError: ApiExceptionRule(403, lambda error: str(error)),
        WorkflowStateConflictError: ApiExceptionRule(409, lambda error: str(error)),
    }
)
async def review_page(
    page_id: int,
    request: ReviewDecisionRequest,
    session: AsyncSession = Depends(get_db_session),
    user: User = Depends(get_current_user),
) -> ApiResponse[PageReviewActionRead]:
    result = await decide_page_review(
        session, page_id=page_id, user=user,
        decision=request.decision, note=request.note,
    )
    return ApiResponse.success(result)


@router.post("/pages/{page_id}/return-to-queue", response_model=ApiResponse[PageReviewActionRead])
@handle_api_exceptions(
    {
        PageNotFoundError: ApiExceptionRule(404, lambda error: str(error)),
        WorkflowAccessDeniedError: ApiExceptionRule(403, lambda error: str(error)),
        WorkflowStateConflictError: ApiExceptionRule(409, lambda error: str(error)),
    }
)
async def return_approved_page(
    page_id: int,
    request: ReturnApprovedPageRequest,
    session: AsyncSession = Depends(get_db_session),
    user: User = Depends(get_current_user),
) -> ApiResponse[PageReviewActionRead]:
    result = await return_approved_page_to_queue(
        session, page_id=page_id, user=user, note=request.note,
    )
    return ApiResponse.success(result)

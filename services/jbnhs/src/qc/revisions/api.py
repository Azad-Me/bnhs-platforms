from __future__ import annotations

import os

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from services.common.cloud import CloudStorage
from services.common.constant.JBNHS.access_level_enum import AccessLevel
from services.common.constant.JBNHS.qc_state_enum import QCState
from services.common.db.dependencies import get_db_session
from services.common.models import User
from services.common.responses import (
    API_ERROR_RESPONSES,
    ApiExceptionRule,
    ApiResponse,
    handle_api_exceptions,
)
from services.user_management.router import get_current_user, require_role
from ..pages.schemas import QCPageRead
from .schemas import (
    PageRevisionRead,
    RevisionComparisonRead,
    RevisionDocumentRead,
    RevisionHistoryItem,
    SaveRevisionRequest,
)
from .service import (
    HistoryRevisionConflictError,
    PageAssetFormatError,
    PageAssetUnavailableError,
    PageNotFoundError,
    RevisionAccessDeniedError,
    RevisionClaimRequiredError,
    RevisionConflictError,
    RevisionDocumentError,
    RevisionNotEditableError,
    RevisionNotFoundError,
    compare_page_revisions,
    list_page_revisions,
    read_page_revision,
    save_page_revision,
)

from services.jbnhs.src.workflow import submit_page_for_review

router = APIRouter(
    prefix="/api",
    tags=["qc"],
    responses=API_ERROR_RESPONSES,
    dependencies=[
        Depends(
            require_role(
                AccessLevel.QC_USER, AccessLevel.PUBLISHER, AccessLevel.ADMIN
            )
        )
    ],
)


@router.post(
    "/pages/{page_id}/revisions",
    response_model=ApiResponse[PageRevisionRead],
    status_code=status.HTTP_201_CREATED,
)
@handle_api_exceptions(
    {
        PageNotFoundError: ApiExceptionRule(404, lambda error: str(error)),
        PageAssetUnavailableError: ApiExceptionRule(
            502, lambda error: str(error)
        ),
        PageAssetFormatError: ApiExceptionRule(502, lambda error: str(error)),
        RevisionClaimRequiredError: ApiExceptionRule(
            409, lambda error: str(error)
        ),
        RevisionConflictError: ApiExceptionRule(
            409, lambda error: str(error)
        ),
        RevisionNotEditableError: ApiExceptionRule(
            409, lambda error: str(error)
        ),
        RevisionDocumentError: ApiExceptionRule(
            422, lambda error: str(error)
        ),
    }
)
async def create_page_revision(
    page_id: int,
    request: SaveRevisionRequest,
    session: AsyncSession = Depends(get_db_session),
    user: User = Depends(get_current_user),
) -> ApiResponse[PageRevisionRead]:
    s3_resource = CloudStorage()
    try:
        result = await save_page_revision(
            session,
            page_id=page_id,
            user=user,
            base_revision_id=request.base_revision_id,
            submitted_document=request.document,
            s3_client=s3_resource.client,
            bucket=os.environ.get("S3_BUCKET", "bnhs-jbnhs-archive"),
        )
        if request.submit_for_review:
            await submit_page_for_review(session, page_id=page_id, user=user)
            result.review_submitted = True
        return ApiResponse.success(result)
    finally:
        s3_resource.close()


@router.get(
    "/pages/{page_id}/revisions",
    response_model=ApiResponse[list[RevisionHistoryItem]],
)
@handle_api_exceptions(
    {
        PageNotFoundError: ApiExceptionRule(404, lambda error: str(error)),
        RevisionAccessDeniedError: ApiExceptionRule(
            403, lambda error: str(error)
        ),
        HistoryRevisionConflictError: ApiExceptionRule(
            409, lambda error: str(error)
        ),
    }
)
async def read_page_revision_history(
    page_id: int,
    session: AsyncSession = Depends(get_db_session),
    user: User = Depends(get_current_user),
) -> ApiResponse[list[RevisionHistoryItem]]:
    revisions = await list_page_revisions(
        session,
        page_id=page_id,
        user=user,
    )
    return ApiResponse.success(revisions)


@router.get(
    "/pages/{page_id}/revisions/{revision_id}",
    response_model=ApiResponse[RevisionDocumentRead],
)
@handle_api_exceptions(
    {
        PageNotFoundError: ApiExceptionRule(404, lambda error: str(error)),
        RevisionNotFoundError: ApiExceptionRule(404, lambda error: str(error)),
        RevisionAccessDeniedError: ApiExceptionRule(
            403, lambda error: str(error)
        ),
        HistoryRevisionConflictError: ApiExceptionRule(
            409, lambda error: str(error)
        ),
        PageAssetUnavailableError: ApiExceptionRule(
            502, lambda error: str(error)
        ),
        PageAssetFormatError: ApiExceptionRule(502, lambda error: str(error)),
    }
)
async def read_page_revision_content(
    page_id: int,
    revision_id: int,
    session: AsyncSession = Depends(get_db_session),
    user: User = Depends(get_current_user),
) -> ApiResponse[RevisionDocumentRead]:
    s3_resource = CloudStorage()
    try:
        result = await read_page_revision(
            session,
            page_id=page_id,
            revision_id=revision_id,
            user=user,
            s3_client=s3_resource.client,
            bucket=os.environ.get("S3_BUCKET", "bnhs-jbnhs-archive"),
        )
        return ApiResponse.success(result)
    finally:
        s3_resource.close()


@router.get(
    "/pages/{page_id}/revisions/{revision_id}/compare",
    response_model=ApiResponse[RevisionComparisonRead],
)
@handle_api_exceptions(
    {
        PageNotFoundError: ApiExceptionRule(404, lambda error: str(error)),
        RevisionNotFoundError: ApiExceptionRule(404, lambda error: str(error)),
        RevisionAccessDeniedError: ApiExceptionRule(
            403, lambda error: str(error)
        ),
        HistoryRevisionConflictError: ApiExceptionRule(
            409, lambda error: str(error)
        ),
        PageAssetUnavailableError: ApiExceptionRule(
            502, lambda error: str(error)
        ),
        PageAssetFormatError: ApiExceptionRule(502, lambda error: str(error)),
    }
)
async def compare_page_revision(
    page_id: int,
    revision_id: int,
    against_revision_id: int | None = Query(default=None, ge=1),
    session: AsyncSession = Depends(get_db_session),
    user: User = Depends(get_current_user),
) -> ApiResponse[RevisionComparisonRead]:
    s3_resource = CloudStorage()
    try:
        result = await compare_page_revisions(
            session,
            page_id=page_id,
            revision_id=revision_id,
            against_revision_id=against_revision_id,
            user=user,
            s3_client=s3_resource.client,
            bucket=os.environ.get("S3_BUCKET", "bnhs-jbnhs-archive"),
        )
        return ApiResponse.success(result)
    finally:
        s3_resource.close()



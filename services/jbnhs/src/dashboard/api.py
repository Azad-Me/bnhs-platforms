from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ....common.db.dependencies import get_db_session
from ....common.responses import API_ERROR_RESPONSES, ApiResponse
from ....common.constant import AccessLevel
from ....user_management.router import get_current_user, require_role

from .schemas import (
    DashboardSummary,
    WeeklyCompletionResponse,
    QCUserStats,
    RecentActivity,
)

from .service import (
    get_dashboard_summary,
    get_weekly_completion,
    get_qc_user_stats,
    get_recent_activity,
)


router = APIRouter(
    prefix="/api",
    tags=["dashboard"],
    responses=API_ERROR_RESPONSES,
    dependencies=[Depends(get_current_user)],
)


@router.get(
    "/dashboard/progress",
    response_model=ApiResponse[DashboardSummary],
)
async def read_dashboard_progress(
    session: AsyncSession = Depends(get_db_session),
) -> ApiResponse[DashboardSummary]:
    return ApiResponse.success(
        await get_dashboard_summary(session)
    )


@router.get(
    "/dashboard/completions/weekly",
    response_model=ApiResponse[WeeklyCompletionResponse],
)
async def read_weekly_completion(
    session: AsyncSession = Depends(get_db_session),
) -> ApiResponse[WeeklyCompletionResponse]:
    return ApiResponse.success(
        await get_weekly_completion(session)
    )


@router.get(
    "/dashboard/qc-users",
    response_model=ApiResponse[list[QCUserStats]],
    dependencies=[
        Depends(require_role(
            AccessLevel.ADMIN,
            AccessLevel.PUBLISHER,
        ))
    ],
)
async def read_qc_user_stats(
    session: AsyncSession = Depends(get_db_session),
) -> ApiResponse[list[QCUserStats]]:
    return ApiResponse.success(
        await get_qc_user_stats(session)
    )

@router.get(
    "/dashboard/recent-activity",
    response_model=ApiResponse[list[RecentActivity]],
    dependencies=[
        Depends(require_role(
            AccessLevel.ADMIN,
            AccessLevel.PUBLISHER,
        ))
    ],
)
async def read_recent_activity(
    session: AsyncSession = Depends(get_db_session),
) -> ApiResponse[list[RecentActivity]]:
    return ApiResponse.success(
        await get_recent_activity(session)
    )
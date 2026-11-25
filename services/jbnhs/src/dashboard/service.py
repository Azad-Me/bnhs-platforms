from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import Date, case, cast, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ....common.constant import (
    ReviewDecision,
    AccessLevel,
    AssignmentStatus,
)

from ....common.constant.JBNHS.qc_state_enum import QCState

from ....common.models import (
    Issue,
    Page,
    Volume,
    Review,
    Revision,
    User,
    Assignment,
)

from .schemas import (
    DashboardSummary,
    WeeklyCompletion,
    WeeklyCompletionResponse,
    QCUserStats,
    RecentActivity,
)


async def get_dashboard_summary(
    session: AsyncSession,
) -> DashboardSummary:

    page_count = func.count(Page.id)

    completed_count = func.coalesce(
        func.sum(
            case((Page.status == QCState.COMPLETED.value, 1), else_=0)
        ),
        0,
    )

    in_review_count = func.coalesce(
        func.sum(
            case((Page.status == QCState.IN_REVIEW.value, 1), else_=0)
        ),
        0,
    )

    row = (
        await session.execute(
            select(
                func.count(func.distinct(Volume.id)).label("volume_count"),
                func.count(func.distinct(Issue.id)).label("issue_count"),
                page_count.label("page_count"),
                completed_count.label("completed_page_count"),
                in_review_count.label("in_review_page_count"),
            )
            .select_from(Volume)
            .outerjoin(Issue, Issue.volume_id == Volume.id)
            .outerjoin(Page, Page.issue_id == Issue.id)
        )
    ).one()

    total_pages = row.page_count
    completed_pages = row.completed_page_count
    in_review_pages = row.in_review_page_count

    return DashboardSummary(
        volume_count=row.volume_count,
        issue_count=row.issue_count,
        page_count=total_pages,
        completed_page_count=completed_pages,
        in_review_page_count=in_review_pages,
        unverified_page_count=total_pages - completed_pages - in_review_pages,
        completion_percent=(
            round(completed_pages * 100 / total_pages, 1)
            if total_pages
            else 0.0
        ),
    )


async def get_weekly_completion(
    session: AsyncSession,
) -> WeeklyCompletionResponse:

    now = datetime.now(timezone.utc)
    today = now.date()

    current_week_start = today - timedelta(
        days=today.weekday()
    )

    start_date = current_week_start - timedelta(weeks=25)

    start_datetime = datetime.combine(
        start_date,
        datetime.min.time(),
        tzinfo=timezone.utc,
    )

    week_column = cast(
        func.date_trunc(
            "week",
            func.timezone("UTC", Review.reviewed_at),
        ),
        Date,
    )

    result = await session.execute(
        select(
            week_column.label("week_start"),
            func.count(
                func.distinct(Revision.page_id)
            ).label("completed_pages"),
        )
        .select_from(Review)
        .join(Revision, Review.revision_id == Revision.id)
        .where(
            Review.decision == ReviewDecision.APPROVED.value,
            Review.reviewed_at >= start_datetime,
            Review.reviewed_at <= now,
        )
        .group_by(week_column)
    )

    completion_counts = {
        row.week_start: row.completed_pages
        for row in result.all()
    }

    weeks = []

    for i in range(26):
        week_start = start_date + timedelta(weeks=i)

        weeks.append(
            WeeklyCompletion(
                week_start=week_start,
                completed_pages=completion_counts.get(
                    week_start, 0
                ),
            )
        )

    return WeeklyCompletionResponse(weeks=weeks)

async def get_qc_user_stats(
    session: AsyncSession,
) -> list[QCUserStats]:

    now = datetime.now(timezone.utc)

    users = (
        await session.scalars(
            select(User)
            .where(
                User.level == AccessLevel.QC_USER.value,
                User.is_active.is_(True),
            )
            .order_by(User.name, User.id)
        )
    ).all()

    completed = dict(
        (await session.execute(
            select(Revision.saved_by, func.count(Page.id))
            .select_from(Page)
            .join(
                Revision,
                Revision.id == Page.current_approved_revision_id,
            )
            .where(Page.status == QCState.COMPLETED.value)
            .group_by(Revision.saved_by)
        )).all()
    )

    latest_reviews = (
        select(
            Revision.page_id.label("page_id"),
            Revision.saved_by.label("user_id"),
            Review.decision.label("decision"),
            func.row_number().over(
                partition_by=Revision.page_id,
                order_by=(
                    Review.reviewed_at.desc(),
                    Review.id.desc(),
                ),
            ).label("rank"),
        )
        .select_from(Review)
        .join(Revision, Revision.id == Review.revision_id)
        .subquery()
    )

    review_counts = (
        await session.execute(
            select(
                latest_reviews.c.user_id,
                Page.status,
                func.count(Page.id),
            )
            .select_from(Page)
            .join(
                latest_reviews,
                latest_reviews.c.page_id == Page.id,
            )
            .where(
                latest_reviews.c.rank == 1,
                (
                    (Page.status == QCState.IN_REVIEW.value)
                    & (latest_reviews.c.decision == ReviewDecision.SUBMITTED.value)
                ) | (
                    (Page.status == QCState.NEEDS_CHANGES.value)
                    & (latest_reviews.c.decision == ReviewDecision.SENT_BACK.value)
                ),
            )
            .group_by(latest_reviews.c.user_id, Page.status)
        )
    ).all()

    counts = {
        (user_id, status): count
        for user_id, status, count in review_counts
    }

    in_progress = dict(
        (await session.execute(
            select(
                Assignment.user_id,
                func.count(func.distinct(Assignment.page_id)),
            )
            .join(Page, Page.id == Assignment.page_id)
            .where(
                Assignment.status == AssignmentStatus.ACTIVE.value,
                Assignment.lock_expires_at > now,
                Page.status == QCState.IN_PROGRESS.value,
            )
            .group_by(Assignment.user_id)
        )).all()
    )

    last_revisions = dict(
        (await session.execute(
            select(Revision.saved_by, func.max(Revision.saved_at))
            .group_by(Revision.saved_by)
        )).all()
    )

    last_assignments = dict(
        (await session.execute(
            select(Assignment.user_id, func.max(Assignment.assigned_at))
            .group_by(Assignment.user_id)
        )).all()
    )

    last_reviews = dict(
        (await session.execute(
            select(Review.reviewer_id, func.max(Review.reviewed_at))
            .group_by(Review.reviewer_id)
        )).all()
    )

    stats = []

    for user in users:
        activity_dates = [
            value for value in (
                last_revisions.get(user.id),
                last_assignments.get(user.id),
                last_reviews.get(user.id),
            )
            if value is not None
        ]

        stats.append(
            QCUserStats(
                user_id=user.id,
                name=user.name,
                completed_pages=completed.get(user.id, 0),
                in_review_pages=counts.get(
                    (user.id, QCState.IN_REVIEW.value), 0
                ),
                sent_back_pages=counts.get(
                    (user.id, QCState.NEEDS_CHANGES.value), 0
                ),
                in_progress_pages=in_progress.get(user.id, 0),
                last_active=max(activity_dates)
                if activity_dates else None,
            )
        )

    return stats

async def get_recent_activity(
    session: AsyncSession,
) -> list[RecentActivity]:

    result = await session.execute(
        select(
            Review.id.label("review_id"),
            User.id.label("user_id"),
            User.name.label("user_name"),
            Review.decision.label("action"),
            Volume.volume_code,
            Issue.issue_code,
            Page.id.label("page_id"),
            Page.page_number,
            Review.reviewed_at.label("timestamp"),
        )
        .select_from(Review)
        .join(User, User.id == Review.reviewer_id)
        .join(Revision, Revision.id == Review.revision_id)
        .join(Page, Page.id == Revision.page_id)
        .join(Issue, Issue.id == Page.issue_id)
        .join(Volume, Volume.id == Issue.volume_id)
        .where(
            Review.decision.in_([
                ReviewDecision.SUBMITTED.value,
                ReviewDecision.APPROVED.value,
            ])
        )
        .order_by(
            Review.reviewed_at.desc(),
            Review.id.desc(),
        )
        .limit(10)
    )

    return [
        RecentActivity(**row)
        for row in result.mappings().all()
    ]
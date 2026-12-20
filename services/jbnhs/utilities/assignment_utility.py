from services.common.models import Assignment
from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from services.common import PageClaimNotFound


async def check_valid_assignment(session: AsyncSession, page_id, user_id) -> list[Assignment]:
    minus_30 = func.now() - func.make_interval(0, 0, 0, 0, 0, 30)
    now = func.now()
    stmt = select(Assignment).where(
        Assignment.assigned_at < now,
        and_(minus_30 <= Assignment.assigned_at, Assignment.assigned_at <= now),
        Assignment.page_id == page_id,
        Assignment.user_id == user_id,
    )

    data = await session.execute(stmt)
    data = data.scalars().all()
    if not data:
        raise PageClaimNotFound("Page must be claimed first!!")

    return data

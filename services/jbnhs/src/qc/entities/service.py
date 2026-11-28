from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from services.common.models import Entity
from .schemas import EntityResponse, EntityRequestPayload
from services.common.models import Page, User
from services.common import PageNotFoundError, NoEntityList
from services.common.constant import EntitiesEnum, ReviewDecision
from .schemas import ReviewDecisionRequest


async def get_entities_list(session: AsyncSession, page_id: int):
    entities_list = await session.scalar(
        select(Entity).where(
            Entity.page_id == page_id,
            Entity.status.in_(
                ReviewDecision.SUBMITTED.label, ReviewDecision.APPROVED.label
            ),
        )
    )
    if not entities_list:
        raise NoEntityList("No entity names for the given page")
    return [EntityResponse.model_validate(ent) for ent in entities_list]


async def add_entities(
    session: AsyncSession,
    page_id: int,
    entity_request_payload: list[EntityRequestPayload],
    user: User,
):
    page = await session.scalar(select(Page).where(Page.id == page_id))
    if page is None:
        raise PageNotFoundError("Page not found.")

    entity_tags = [
        EntitiesEnum.from_label(ent.entity_tag) for ent in entity_request_payload
    ]

    entity_payload_list = [
        Entity(
            **entity,
            page_id=page_id,
            status=ReviewDecision.SUBMITTED.label,
            created_by=user.id
        )
        for entity in entity_request_payload
    ]

    session.add_all(entity_payload_list)
    session.flush()
    return


async def entity_review(
    page_id: int,
    entity_id: int,
    user: User,
    decision: ReviewDecisionRequest,
    session: AsyncSession,
):
    page = await session.scalar(select(Page).where(Page.id == page_id))
    if page is None:
        raise PageNotFoundError("Page not found.")

    is_entity = await session.scalar(
        select(Entity).where(Entity.entity_id == entity_id)
    )
    if not is_entity:
        raise PageNotFoundError("Invalid entity id!")

    await session.scalar(
        update(Entity)
        .where(Entity.entity_id == entity_id)
        .values(
            status=ReviewDecisionRequest.decision,
            reviewer_id = User.id
        )
    )

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from services.common.models import Entity
from .schemas import EntityResponse, EntityRequestPayload
from services.common.models import Page
from services.common import PageNotFoundError
from services.common.constant import EntitiesEnum, ReviewDecision


async def get_entities_list(session: AsyncSession, page_id: int):
    entities_list = await session.scalar(
        select(Entity).where(
            Entity.page_id == page_id,
            Entity.status == ReviewDecision.SUBMITTED.label
        )
    )

    return [EntityResponse.model_validate(ent) for ent in entities_list]


async def add_entities(
    session: AsyncSession,
    page_id: int,
    entity_request_payload: list[EntityRequestPayload],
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
            page_id = page_id
        )
        for entity in entity_request_payload
    ]

    session.add_all(entity_payload_list)
    session.flush()
    return 

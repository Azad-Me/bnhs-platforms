from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select, update
from services.common.models import Entity, Issue
from .schemas import EntityResponse, EntityRequestPayload
from services.common.models import Page, User
from services.common import PageNotFoundError, NoEntityList
from services.common.constant import ReviewDecision, QCState
from .schemas import ReviewDecisionRequest
from ..service import _read_json_object
from services.common.cloud import CloudStorage
import os


async def get_entities_list(session: AsyncSession, page_id: int):
    result = await session.scalars(
        select(Entity).where(
            Entity.page_id == page_id,
        )
    )
    entities_list = result.all()

    if not entities_list:
        raise NoEntityList("No entity names for the given page")

    entities_data =  [
        EntityResponse.model_validate(ent, from_attributes=True).model_dump()
        for ent in entities_list
    ]

    en_analytics = {}
    for en in entities_data:
        en_analytics.setdefault(f"{en.get('entity_value').strip()}:{en.get('page_id')}",[en])


    return en_analytics

async def add_entities(
    session: AsyncSession,
    page_id: int,
    entity_request_payload: EntityRequestPayload,
    user: User,
):
    page = await session.scalar(select(Page).where(Page.id == page_id))

    if page is None:
        raise PageNotFoundError("Page not found.")

    issue_id = page.issue_id

    values = entity_request_payload.model_dump(exclude={"entity_id"}, mode="json")
    entity = (
        await session.scalar(
            select(Entity)
            .where(Entity.entity_id == entity_request_payload.entity_id)
            .with_for_update()
        )
        if entity_request_payload.entity_id is not None
        else None
    )

    if entity is not None:
        if entity.page_id != page_id:
            raise PageNotFoundError("Entity does not belong to this page.")
        for field, value in values.items():
            setattr(entity, field, value)
        entity.status = ReviewDecision.SUBMITTED.label
        entity.reviewer_id = None
        entity.updated_at = func.now()
        return entity

    entity = Entity(
        **values,
        page_id=page_id,
        status=ReviewDecision.SUBMITTED.label,
        created_by=user.id,
        reviewer_id=None,
    )
    if entity_request_payload.entity_id is not None:
        entity.entity_id = entity_request_payload.entity_id
    session.add(entity)

    await session.flush()
    return entity


async def entities_in_whole_issue(
    session: AsyncSession, word_address: str, issue_id: int, entity_value: str, payload:EntityRequestPayload
):
    entity_request_payload:list[EntityRequestPayload] = []
    s3_resource = CloudStorage()
    stmt = select(Page).where(Page.issue_id == issue_id)
    page_list = await session.scalar(stmt)

    if not page_list:
        raise PageNotFoundError("page list not found")
    for p in page_list:
        document = _read_json_object(
            s3_resource.client,
            bucket=os.environ.get("S3_BUCKET", "bnhs-jbnhs-archive"),
            key=p.ocr_s3_key,
        )
        page_id = p.id

        lines = document.get("lines")
        if not lines:
            return
        lines_id = lines.get("id")
        for w in lines:
            words = w.get("words")

            for word in words:
                text = word.get("t")
                if not text:
                    continue

                if text != entity_value:
                    continue
                word_id = word.get("id")
                payload.word_address =  f"{lines_id}.{word_id}"

                entity_request_payload.append(payload)

    session.add_all(entity_request_payload)
               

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
        .values(status=ReviewDecisionRequest.decision, reviewer_id=User.id)
    )

async def submit_entities_status(session:AsyncSession ,page_id:int):
    stmt = update(Page).where(
        Page.id == page_id
    ).values(
        entities_status = QCState.IN_REVIEW.label
    )
    await session.execute(stmt)
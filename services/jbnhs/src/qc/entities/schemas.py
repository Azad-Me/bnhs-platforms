from pydantic import BaseModel, Field, model_validator
from services.common.constant import EntitiesEnum
from services.common.constant import ReviewAction


class EntityResponse(BaseModel):
    entity_id: int
    page_id:int
    entity_tag: str
    entity_value: str
    omeka_tag: str | None = ""
    omeka_text: str
    status: str
    revision_text: str
    count_on_page: str = 0


class ReviewDecisionRequest(BaseModel):
    decision: ReviewAction
    note: str | None = None

class EntityRequestPayload(BaseModel):
    entity_tag: EntitiesEnum
    entity_value: str
    omeka_tag: str | None = ""
    omeka_text: str
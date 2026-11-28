from pydantic import BaseModel, Field
from services.common.constant import EntitiesEnum

class EntityResponse(BaseModel):
    entity_id: int
    page_id:int
    entity_tag: str
    entity_value: str
    omeka_tag: str | None = ""
    omeka_text: str
    revision_text: str
    count_on_page: str = 0

class EntityRequestPayload(BaseModel):
    entity_tag: EntitiesEnum
    entity_value: str
    omeka_tag: str | None = ""
    omeka_text: str
from pydantic import BaseModel, Field

class EntityResponse(BaseModel):
    entity_id: int
    entity_tag: str
    omeka_tag: str | None = ""
    omeka_text: str
    revision_text: str
    count_on_page: str = 0
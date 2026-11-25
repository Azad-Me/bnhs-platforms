from sqlalchemy import Integer, Text
from sqlalchemy.orm import Mapped, mapped_column

from ...db.base import Base


class Entity(Base):
    __tablename__ = "entities"

    entity_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    entity_tag: Mapped[str] = mapped_column(Text, nullable=False)
    entity_value: Mapped[str] = mapped_column(Text, nullable=False)
    omeka_tag: Mapped[str | None] = mapped_column(
        Text, nullable=True, default="", server_default=""
    )
    omeka_text: Mapped[str] = mapped_column(Text, nullable=False)

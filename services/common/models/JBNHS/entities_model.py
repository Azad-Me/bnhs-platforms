from sqlalchemy import Integer, Text, DateTime, func, BigInteger, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from ...db.base import Base


class Entity(Base):
    __tablename__ = "entities"

    entity_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    page_id: Mapped[int] = mapped_column(Integer, nullable=False)
    entity_tag: Mapped[str] = mapped_column(Text, nullable=False)
    entity_value: Mapped[str] = mapped_column(Text, nullable=False)
    omeka_tag: Mapped[str | None] = mapped_column(
        Text, nullable=True, default="", server_default=""
    )
    omeka_text: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False)
    created_by: Mapped[str] = mapped_column(
        BigInteger, ForeignKey("users.id"),  nullable=False
    )
    reviewer_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("users.id"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    word_address: Mapped[str] = mapped_column(String, nullable=False)

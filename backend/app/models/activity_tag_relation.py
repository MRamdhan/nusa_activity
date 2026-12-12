from datetime import datetime

from sqlalchemy import (
    BigInteger,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class ActivityTagRelation(Base):
    __tablename__ = "activity_tag_relations"

    __table_args__ = (
        UniqueConstraint(
            "activity_id",
            "tag_id",
            name="uq_activity_tag_relation",
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    activity_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "activities.id",
            ondelete="CASCADE",
        ),
        nullable=False,
    )

    tag_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "activity_tags.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )
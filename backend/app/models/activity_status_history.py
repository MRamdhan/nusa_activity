from datetime import datetime

from sqlalchemy import (
    BigInteger,
    DateTime,
    Enum as SAEnum,
    ForeignKey,
    Index,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base
from app.models.activity_enums import ActivityStatus


class ActivityStatusHistory(Base):
    __tablename__ = "activity_status_histories"

    __table_args__ = (
        Index(
            "ix_activity_status_histories_activity_date",
            "activity_id",
            "created_at",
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
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    changed_by: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey(
            "users.id",
            ondelete="SET NULL",
        ),
        nullable=True,
    )

    previous_status: Mapped[ActivityStatus | None] = (
        mapped_column(
            SAEnum(
                ActivityStatus,
                name="activitypreviousstatus",
                values_callable=lambda enum_class: [
                    item.value for item in enum_class
                ],
                validate_strings=True,
            ),
            nullable=True,
        )
    )

    new_status: Mapped[ActivityStatus] = mapped_column(
        SAEnum(
            ActivityStatus,
            name="activitynewstatus",
            values_callable=lambda enum_class: [
                item.value for item in enum_class
            ],
            validate_strings=True,
        ),
        nullable=False,
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )
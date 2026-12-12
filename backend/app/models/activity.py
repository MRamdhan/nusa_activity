from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    Enum as SAEnum,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base
from app.models.activity_enums import (
    ActivityMode,
    ActivityStatus,
)


class Activity(Base):
    __tablename__ = "activities"

    __table_args__ = (
        CheckConstraint(
            "end_date > start_date",
            name="ck_activities_event_dates",
        ),
        CheckConstraint(
            "registration_end >= registration_start",
            name="ck_activities_registration_dates",
        ),
        CheckConstraint(
            "registration_end <= start_date",
            name="ck_activities_registration_deadline",
        ),
        CheckConstraint(
            "quota IS NULL OR quota > 0",
            name="ck_activities_positive_quota",
        ),
        CheckConstraint(
            "price >= 0",
            name="ck_activities_nonnegative_price",
        ),
        Index(
            "ix_activities_status_start_date",
            "status",
            "start_date",
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    category_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "categories.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    organization_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey(
            "organizations.id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    created_by: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "users.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    updated_by: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey(
            "users.id",
            ondelete="SET NULL",
        ),
        nullable=True,
    )

    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    slug: Mapped[str] = mapped_column(
        String(280),
        unique=True,
        nullable=False,
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    organizer_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    requirements: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    benefits: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    poster_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    location: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    meeting_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    activity_mode: Mapped[ActivityMode] = mapped_column(
        SAEnum(
            ActivityMode,
            name="activitymode",
            values_callable=lambda enum_class: [
                item.value for item in enum_class
            ],
            validate_strings=True,
        ),
        nullable=False,
    )

    start_date: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
    )

    end_date: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
    )

    registration_start: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
    )

    registration_end: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
    )

    quota: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    price: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        default=Decimal("0.00"),
        server_default="0.00",
        nullable=False,
    )

    contact_person: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    contact_phone: Mapped[str | None] = mapped_column(
        String(25),
        nullable=True,
    )

    status: Mapped[ActivityStatus] = mapped_column(
        SAEnum(
            ActivityStatus,
            name="activitystatus",
            values_callable=lambda enum_class: [
                item.value for item in enum_class
            ],
            validate_strings=True,
        ),
        default=ActivityStatus.DRAFT,
        server_default="draft",
        nullable=False,
    )

    reviewed_by: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey(
            "users.id",
            ondelete="SET NULL",
        ),
        nullable=True,
    )

    reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    rejection_reason: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    published_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

from datetime import datetime, timezone
from decimal import Decimal
from typing import Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

from app.models.activity_enums import (
    ActivityMode,
    ActivityStatus,
)


def normalize_datetime(value: datetime) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(
            "Datetime must include timezone information"
        )

    return value.astimezone(timezone.utc).replace(
        tzinfo=None,
        microsecond=0,
    )


class ActivityBase(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    category_id: int = Field(gt=0)

    organization_id: int | None = Field(
        default=None,
        gt=0,
    )

    title: str = Field(
        min_length=5,
        max_length=255,
    )

    description: str = Field(
        min_length=10,
        max_length=10000,
    )

    organizer_name: str = Field(
        min_length=2,
        max_length=150,
    )

    requirements: str | None = Field(
        default=None,
        max_length=10000,
    )

    benefits: str | None = Field(
        default=None,
        max_length=10000,
    )

    poster_url: str | None = Field(
        default=None,
        max_length=500,
    )

    location: str | None = Field(
        default=None,
        max_length=255,
    )

    meeting_url: str | None = Field(
        default=None,
        max_length=500,
    )

    activity_mode: ActivityMode

    start_date: datetime

    end_date: datetime

    registration_start: datetime

    registration_end: datetime

    quota: int | None = Field(
        default=None,
        gt=0,
        le=2147483647,
    )

    price: Decimal = Field(
        default=Decimal("0.00"),
        ge=0,
        max_digits=12,
        decimal_places=2,
    )

    contact_person: str | None = Field(
        default=None,
        max_length=150,
    )

    contact_phone: str | None = Field(
        default=None,
        max_length=25,
    )

    @field_validator(
        "start_date",
        "end_date",
        "registration_start",
        "registration_end",
    )
    @classmethod
    def validate_datetime(
        cls,
        value: datetime,
    ) -> datetime:
        return normalize_datetime(value)

    @model_validator(mode="after")
    def validate_activity(self) -> Self:

        if self.end_date <= self.start_date:
            raise ValueError(
                "End date must be after start date"
            )

        if self.registration_end < self.registration_start:
            raise ValueError(
                "Registration end must not be before registration start"
            )

        if self.registration_end > self.start_date:
            raise ValueError(
                "Registration must end before or at activity start"
            )

        if self.activity_mode in (
            ActivityMode.OFFLINE,
            ActivityMode.HYBRID,
        ) and not self.location:
            raise ValueError(
                "Location is required for offline or hybrid activities"
            )

        return self


class ActivityCreate(ActivityBase):
    pass


class ActivityUpdate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    category_id: int | None = Field(
        default=None,
        gt=0,
    )

    title: str | None = Field(
        default=None,
        min_length=5,
        max_length=255,
    )

    description: str | None = Field(
        default=None,
        min_length=10,
        max_length=10000,
    )

    organizer_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150,
    )

    requirements: str | None = Field(
        default=None,
        max_length=10000,
    )

    benefits: str | None = Field(
        default=None,
        max_length=10000,
    )

    poster_url: str | None = Field(
        default=None,
        max_length=500,
    )

    location: str | None = Field(
        default=None,
        max_length=255,
    )

    meeting_url: str | None = Field(
        default=None,
        max_length=500,
    )

    activity_mode: ActivityMode | None = None

    start_date: datetime | None = None

    end_date: datetime | None = None

    registration_start: datetime | None = None

    registration_end: datetime | None = None

    quota: int | None = Field(
        default=None,
        gt=0,
        le=2147483647,
    )

    price: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=12,
        decimal_places=2,
    )

    contact_person: str | None = Field(
        default=None,
        max_length=150,
    )

    contact_phone: str | None = Field(
        default=None,
        max_length=25,
    )

    @field_validator(
        "category_id",
        "title",
        "description",
        "organizer_name",
        "activity_mode",
        "price",
    )
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError(
                "Field cannot be null"
            )

        return value

    @field_validator(
        "start_date",
        "end_date",
        "registration_start",
        "registration_end",
    )
    @classmethod
    def validate_datetime(
        cls,
        value: datetime | None,
    ) -> datetime:
        if value is None:
            raise ValueError(
                "Datetime cannot be null"
            )

        return normalize_datetime(value)


class ActivityPublicResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int

    category_id: int

    organization_id: int | None

    title: str

    slug: str

    description: str

    organizer_name: str

    requirements: str | None

    benefits: str | None

    poster_url: str | None

    location: str | None

    activity_mode: ActivityMode

    start_date: datetime

    end_date: datetime

    registration_start: datetime

    registration_end: datetime

    quota: int | None

    price: Decimal

    contact_person: str | None

    contact_phone: str | None

    status: ActivityStatus

    published_at: datetime | None

    created_at: datetime

    updated_at: datetime


class ActivityResponse(ActivityPublicResponse):

    meeting_url: str | None

    created_by: int

    updated_by: int | None

    reviewed_by: int | None

    reviewed_at: datetime | None

    rejection_reason: str | None

    deleted_at: datetime | None


class ActivityFilter(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    search: str | None = Field(
        default=None,
        max_length=255,
    )

    category_id: int | None = Field(
        default=None,
        gt=0,
    )

    organization_id: int | None = Field(
        default=None,
        gt=0,
    )

    activity_mode: ActivityMode | None = None

    status: ActivityStatus | None = None

    is_free: bool | None = None

    start_from: datetime | None = None

    start_until: datetime | None = None

    @field_validator(
        "start_from",
        "start_until",
    )
    @classmethod
    def validate_datetime(
        cls,
        value: datetime | None,
    ) -> datetime | None:

        if value is None:
            return None

        return normalize_datetime(value)

    @model_validator(mode="after")
    def validate_date_range(self) -> Self:

        if (
            self.start_from is not None
            and self.start_until is not None
            and self.start_from > self.start_until
        ):
            raise ValueError(
                "Start from must not be after start until"
            )

        return self


class ActivityReject(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    rejection_reason: str = Field(
        min_length=5,
        max_length=5000,
    )


class ActivityWorkflowAction(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    notes: str | None = Field(
        default=None,
        max_length=5000,
    )

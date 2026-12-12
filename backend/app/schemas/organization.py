from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
)


class OrganizationBase(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    name: str = Field(
        min_length=3,
        max_length=150,
    )

    abbreviation: str | None = Field(
        default=None,
        max_length=30,
    )

    organization_type: str = Field(
        min_length=2,
        max_length=100,
    )

    description: str | None = Field(
        default=None,
        max_length=10000,
    )

    email: EmailStr | None = Field(
        default=None,
        max_length=255,
    )

    phone_number: str | None = Field(
        default=None,
        max_length=25,
    )


class OrganizationCreate(OrganizationBase):
    pass


class OrganizationUpdate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    name: str | None = Field(
        default=None,
        min_length=3,
        max_length=150,
    )

    abbreviation: str | None = Field(
        default=None,
        max_length=30,
    )

    organization_type: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    description: str | None = Field(
        default=None,
        max_length=10000,
    )

    email: EmailStr | None = Field(
        default=None,
        max_length=255,
    )

    phone_number: str | None = Field(
        default=None,
        max_length=25,
    )

    is_active: bool | None = None

    @field_validator(
        "name",
        "organization_type",
        "is_active",
    )
    @classmethod
    def reject_null(cls, value):

        if value is None:
            raise ValueError(
                "Field cannot be null"
            )

        return value


class OrganizationResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int

    name: str

    slug: str

    abbreviation: str | None

    organization_type: str

    description: str | None

    email: str | None

    phone_number: str | None

    is_verified: bool

    is_active: bool

    created_at: datetime

    updated_at: datetime


class OrganizationVerification(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
    )

    is_verified: bool


class OrganizationMemberCreate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    user_id: int = Field(gt=0)

    position: str = Field(
        default="member",
        min_length=2,
        max_length=100,
    )


class OrganizationMemberUpdate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    position: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    is_active: bool | None = None

    @field_validator(
        "position",
        "is_active",
    )
    @classmethod
    def reject_null(cls, value):

        if value is None:
            raise ValueError(
                "Field cannot be null"
            )

        return value


class OrganizationMemberResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int

    organization_id: int

    user_id: int

    position: str

    is_active: bool

    joined_at: datetime
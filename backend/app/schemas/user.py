from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
)

from app.models.user import UserRole


class UserBase(BaseModel):

    name: str = Field(
        min_length=3,
        max_length=150,
    )

    email: EmailStr = Field(
        max_length=255,
    )


class UserCreate(UserBase):

    password: str = Field(
        min_length=8,
        max_length=128,
    )

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=False,
    )


class UserResponse(UserBase):

    id: int
    role: UserRole
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )
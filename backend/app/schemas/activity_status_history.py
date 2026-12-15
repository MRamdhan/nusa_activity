
from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
)

from app.models.activity_enums import ActivityStatus


class ActivityStatusHistoryResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int

    activity_id: int

    changed_by: int | None

    previous_status: ActivityStatus | None

    new_status: ActivityStatus

    notes: str | None

    created_at: datetime

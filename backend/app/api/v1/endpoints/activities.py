
from datetime import datetime

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path,
    Query,
    status,
)
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.api.dependencies import require_roles
from app.database.session import get_db

from app.models.user import User, UserRole
from app.models.activity_enums import (
    ActivityMode,
    ActivityStatus,
)

from app.schemas.common import (
    PaginationParams,
    PaginatedResponse,
    MessageResponse,
)

from app.schemas.activity import (
    ActivityCreate,
    ActivityUpdate,
    ActivityFilter,
    ActivityResponse,
    ActivityPublicResponse,
)

from app.schemas.activity_status_history import (
    ActivityStatusHistoryResponse,
)

from app.services.activity_service import ActivityService


router = APIRouter()


# ==================================================
# PAGINATION DEPENDENCY
# ==================================================

def get_pagination(
    page: int = Query(
        default=1,
        ge=1,
    ),
    page_size: int = Query(
        default=10,
        ge=1,
        le=100,
    ),
) -> PaginationParams:

    return PaginationParams(
        page=page,
        page_size=page_size,
    )


# ==================================================
# BUILD ACTIVITY FILTERS
# ==================================================

def build_activity_filters(
    **data,
) -> ActivityFilter:

    try:

        return ActivityFilter.model_validate(
            data
        )

    except ValidationError as exc:

        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=exc.errors(
                include_url=False,
                include_context=False,
                include_input=False,
            ),
        ) from exc


# ==================================================
# PUBLIC FILTER DEPENDENCY
# ==================================================

def get_public_filters(
    search: str | None = Query(
        default=None,
        max_length=255,
    ),
    category_id: int | None = Query(
        default=None,
        gt=0,
    ),
    organization_id: int | None = Query(
        default=None,
        gt=0,
    ),
    activity_mode: ActivityMode | None = Query(
        default=None,
    ),
    is_free: bool | None = Query(
        default=None,
    ),
    start_from: datetime | None = Query(
        default=None,
    ),
    start_until: datetime | None = Query(
        default=None,
    ),
) -> ActivityFilter:

    return build_activity_filters(
        search=search,
        category_id=category_id,
        organization_id=organization_id,
        activity_mode=activity_mode,
        is_free=is_free,
        start_from=start_from,
        start_until=start_until,
        status=ActivityStatus.PUBLISHED,
    )


# ==================================================
# INTERNAL FILTER DEPENDENCY
# ==================================================

def get_internal_filters(
    search: str | None = Query(
        default=None,
        max_length=255,
    ),
    category_id: int | None = Query(
        default=None,
        gt=0,
    ),
    organization_id: int | None = Query(
        default=None,
        gt=0,
    ),
    activity_mode: ActivityMode | None = Query(
        default=None,
    ),
    activity_status: ActivityStatus | None = Query(
        default=None,
        alias="status",
    ),
    is_free: bool | None = Query(
        default=None,
    ),
    start_from: datetime | None = Query(
        default=None,
    ),
    start_until: datetime | None = Query(
        default=None,
    ),
) -> ActivityFilter:

    return build_activity_filters(
        search=search,
        category_id=category_id,
        organization_id=organization_id,
        activity_mode=activity_mode,
        status=activity_status,
        is_free=is_free,
        start_from=start_from,
        start_until=start_until,
    )


# ==================================================
# GET PUBLIC ACTIVITIES
# ==================================================

@router.get(
    "",
    response_model=PaginatedResponse[
        ActivityPublicResponse
    ],
    summary="Get public activities",
)
def get_public_activities(
    pagination: PaginationParams = Depends(
        get_pagination
    ),
    filters: ActivityFilter = Depends(
        get_public_filters
    ),
    db: Session = Depends(get_db),
):

    return ActivityService(db).get_public_activities(
        pagination=pagination,
        filters=filters,
    )


# ==================================================
# GET ALL ACTIVITIES - ADMIN
# ==================================================

@router.get(
    "/admin/all",
    response_model=PaginatedResponse[
        ActivityResponse
    ],
    summary="Get all activities for administrator",
)
def get_all_activities(
    pagination: PaginationParams = Depends(
        get_pagination
    ),
    filters: ActivityFilter = Depends(
        get_internal_filters
    ),
    include_deleted: bool = Query(
        default=False,
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):

    return ActivityService(db).get_all_activities(
        pagination=pagination,
        filters=filters,
        current_user=current_user,
        include_deleted=include_deleted,
    )


# ==================================================
# GET MY ORGANIZATION ACTIVITIES
# ==================================================

@router.get(
    "/me",
    response_model=PaginatedResponse[
        ActivityResponse
    ],
    summary="Get my organization activities",
)
def get_my_activities(
    pagination: PaginationParams = Depends(
        get_pagination
    ),
    filters: ActivityFilter = Depends(
        get_internal_filters
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ORGANIZATION)
    ),
):

    return ActivityService(db).get_my_activities(
        pagination=pagination,
        filters=filters,
        current_user=current_user,
    )


# ==================================================
# GET PUBLIC ACTIVITY BY SLUG
# ==================================================

@router.get(
    "/slug/{slug}",
    response_model=ActivityPublicResponse,
    summary="Get public activity by slug",
)
def get_public_activity_by_slug(
    slug: str = Path(
        ...,
        min_length=1,
        max_length=280,
    ),
    db: Session = Depends(get_db),
):

    return (
        ActivityService(db)
        .get_public_activity_by_slug(slug)
    )


# ==================================================
# GET INTERNAL ACTIVITY DETAIL
# ==================================================

@router.get(
    "/manage/{activity_id}",
    response_model=ActivityResponse,
    summary="Get activity management detail",
)
def get_activity(
    activity_id: int = Path(
        ...,
        gt=0,
    ),
    include_deleted: bool = Query(
        default=False,
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(
            UserRole.ADMIN,
            UserRole.ORGANIZATION,
        )
    ),
):

    return ActivityService(db).get_activity(
        activity_id=activity_id,
        current_user=current_user,
        include_deleted=include_deleted,
    )


# ==================================================
# GET PUBLIC ACTIVITY DETAIL
# ==================================================

@router.get(
    "/{activity_id}",
    response_model=ActivityPublicResponse,
    summary="Get public activity detail",
)
def get_public_activity(
    activity_id: int = Path(
        ...,
        gt=0,
    ),
    db: Session = Depends(get_db),
):

    return ActivityService(db).get_public_activity(
        activity_id=activity_id,
    )


# ==================================================
# CREATE ACTIVITY
# ==================================================

@router.post(
    "",
    response_model=ActivityResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create draft activity",
)
def create_activity(
    payload: ActivityCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(
            UserRole.ADMIN,
            UserRole.ORGANIZATION,
        )
    ),
):

    return ActivityService(db).create_activity(
        payload=payload,
        current_user=current_user,
    )


# ==================================================
# UPDATE ACTIVITY
# ==================================================

@router.patch(
    "/{activity_id}",
    response_model=ActivityResponse,
    summary="Update draft activity",
)
def update_activity(
    payload: ActivityUpdate,
    activity_id: int = Path(
        ...,
        gt=0,
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(
            UserRole.ADMIN,
            UserRole.ORGANIZATION,
        )
    ),
):

    return ActivityService(db).update_activity(
        activity_id=activity_id,
        payload=payload,
        current_user=current_user,
    )


# ==================================================
# SOFT DELETE ACTIVITY
# ==================================================

@router.delete(
    "/{activity_id}",
    response_model=MessageResponse,
    summary="Soft delete draft activity",
)
def delete_activity(
    activity_id: int = Path(
        ...,
        gt=0,
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(
            UserRole.ADMIN,
            UserRole.ORGANIZATION,
        )
    ),
):

    return ActivityService(db).delete_activity(
        activity_id=activity_id,
        current_user=current_user,
    )


# ==================================================
# GET ACTIVITY STATUS HISTORIES
# ==================================================

@router.get(
    "/{activity_id}/histories",
    response_model=PaginatedResponse[
        ActivityStatusHistoryResponse
    ],
    summary="Get activity status histories",
)
def get_activity_status_histories(
    activity_id: int = Path(
        ...,
        gt=0,
    ),
    pagination: PaginationParams = Depends(
        get_pagination
    ),
    include_deleted: bool = Query(
        default=False,
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(
            UserRole.ADMIN,
            UserRole.ORGANIZATION,
        )
    ),
):

    return ActivityService(db).get_status_histories(
        activity_id=activity_id,
        pagination=pagination,
        current_user=current_user,
        include_deleted=include_deleted,
    )
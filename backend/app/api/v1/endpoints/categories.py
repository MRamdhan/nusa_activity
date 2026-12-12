from fastapi import (
    APIRouter,
    Depends,
    Path,
    Query,
    status,
)

from sqlalchemy.orm import Session

from app.api.dependencies import require_roles
from app.database.session import get_db
from app.models.user import User, UserRole

from app.schemas.category import (
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse,
)

from app.schemas.common import (
    PaginationParams,
    PaginatedResponse,
    MessageResponse,
)

from app.services.category_service import CategoryService


router = APIRouter()


# ==================================================
# PUBLIC: GET ACTIVE CATEGORIES
# ==================================================

@router.get(
    "",
    response_model=PaginatedResponse[CategoryResponse],
    summary="Get active categories",
)
def get_categories(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(
        default=None,
        max_length=100,
    ),
    db: Session = Depends(get_db),
):

    pagination = PaginationParams(
        page=page,
        page_size=page_size,
    )

    service = CategoryService(db)

    return service.get_categories(
        pagination=pagination,
        search=search,
        is_active=True,
    )


# ==================================================
# ADMIN: GET ALL CATEGORIES
# ==================================================

@router.get(
    "/admin/all",
    response_model=PaginatedResponse[CategoryResponse],
    summary="Get all categories for administrator",
)
def get_all_categories(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(
        default=None,
        max_length=100,
    ),
    is_active: bool | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):

    pagination = PaginationParams(
        page=page,
        page_size=page_size,
    )

    service = CategoryService(db)

    return service.get_categories(
        pagination=pagination,
        search=search,
        is_active=is_active,
    )


# ==================================================
# PUBLIC: GET CATEGORY DETAIL
# ==================================================

@router.get(
    "/{category_id}",
    response_model=CategoryResponse,
    summary="Get active category detail",
)
def get_category(
    category_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
):

    service = CategoryService(db)

    return service.get_category(
        category_id=category_id,
        include_inactive=False,
    )


# ==================================================
# ADMIN: CREATE CATEGORY
# ==================================================

@router.post(
    "",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create category",
)
def create_category(
    payload: CategoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):

    service = CategoryService(db)

    return service.create_category(payload)


# ==================================================
# ADMIN: UPDATE CATEGORY
# ==================================================

@router.patch(
    "/{category_id}",
    response_model=CategoryResponse,
    summary="Update category",
)
def update_category(
    payload: CategoryUpdate,
    category_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):

    service = CategoryService(db)

    return service.update_category(
        category_id=category_id,
        payload=payload,
    )


# ==================================================
# ADMIN: DEACTIVATE CATEGORY
# ==================================================

@router.delete(
    "/{category_id}",
    response_model=MessageResponse,
    summary="Deactivate category",
)
def deactivate_category(
    category_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):

    service = CategoryService(db)

    return service.deactivate_category(
        category_id=category_id,
    )
from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import require_roles
from app.database.session import get_db
from app.models.user import User, UserRole

from app.schemas.common import (
    PaginationParams,
    PaginatedResponse,
    MessageResponse,
)

from app.schemas.organization import (
    OrganizationCreate,
    OrganizationUpdate,
    OrganizationResponse,
    OrganizationVerification,
    OrganizationMemberCreate,
    OrganizationMemberUpdate,
    OrganizationMemberResponse,
)

from app.services.organization_service import OrganizationService


router = APIRouter()


# ==================================================
# PUBLIC ORGANIZATION
# ==================================================

@router.get(
    "",
    response_model=PaginatedResponse[OrganizationResponse],
    summary="Get public organizations",
)
def get_organizations(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None, max_length=150),
    organization_type: str | None = Query(
        default=None,
        max_length=100,
    ),
    db: Session = Depends(get_db),
):

    service = OrganizationService(db)

    return service.get_organizations(
        pagination=PaginationParams(
            page=page,
            page_size=page_size,
        ),
        search=search,
        is_active=True,
        is_verified=True,
        organization_type=organization_type,
    )


# ==================================================
# ADMIN ORGANIZATION LIST
# ==================================================

@router.get(
    "/admin/all",
    response_model=PaginatedResponse[OrganizationResponse],
    summary="Get all organizations for administrator",
)
def get_all_organizations(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None, max_length=150),
    is_active: bool | None = Query(default=None),
    is_verified: bool | None = Query(default=None),
    organization_type: str | None = Query(
        default=None,
        max_length=100,
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):

    service = OrganizationService(db)

    return service.get_organizations(
        pagination=PaginationParams(
            page=page,
            page_size=page_size,
        ),
        search=search,
        is_active=is_active,
        is_verified=is_verified,
        organization_type=organization_type,
    )


# ==================================================
# MY ORGANIZATIONS
# ==================================================

@router.get(
    "/me",
    response_model=PaginatedResponse[OrganizationResponse],
    summary="Get current user's organizations",
)
def get_my_organizations(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ORGANIZATION)
    ),
):

    service = OrganizationService(db)

    return service.get_my_organizations(
        user_id=current_user.id,
        pagination=PaginationParams(
            page=page,
            page_size=page_size,
        ),
    )


# ==================================================
# ORGANIZATION DETAIL
# ==================================================

@router.get(
    "/{organization_id}",
    response_model=OrganizationResponse,
    summary="Get public organization detail",
)
def get_organization(
    organization_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
):

    service = OrganizationService(db)

    return service.get_organization(
        organization_id=organization_id,
        include_hidden=False,
    )


# ==================================================
# CREATE ORGANIZATION
# ==================================================

@router.post(
    "",
    response_model=OrganizationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create organization",
)
def create_organization(
    payload: OrganizationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):

    service = OrganizationService(db)

    return service.create_organization(payload)


# ==================================================
# UPDATE ORGANIZATION
# ==================================================

@router.patch(
    "/{organization_id}",
    response_model=OrganizationResponse,
    summary="Update organization",
)
def update_organization(
    payload: OrganizationUpdate,
    organization_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):

    service = OrganizationService(db)

    return service.update_organization(
        organization_id=organization_id,
        payload=payload,
    )


# ==================================================
# VERIFY ORGANIZATION
# ==================================================

@router.patch(
    "/{organization_id}/verification",
    response_model=OrganizationResponse,
    summary="Verify or unverify organization",
)
def verify_organization(
    payload: OrganizationVerification,
    organization_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):

    service = OrganizationService(db)

    return service.verify_organization(
        organization_id=organization_id,
        payload=payload,
    )


# ==================================================
# DEACTIVATE ORGANIZATION
# ==================================================

@router.delete(
    "/{organization_id}",
    response_model=MessageResponse,
    summary="Deactivate organization",
)
def deactivate_organization(
    organization_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):

    service = OrganizationService(db)

    return service.deactivate_organization(
        organization_id=organization_id,
    )


# ==================================================
# ORGANIZATION MEMBERS
# ==================================================

@router.get(
    "/{organization_id}/members",
    response_model=PaginatedResponse[OrganizationMemberResponse],
    summary="Get organization members",
)
def get_organization_members(
    organization_id: int = Path(..., gt=0),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    is_active: bool | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):

    service = OrganizationService(db)

    return service.get_members(
        organization_id=organization_id,
        pagination=PaginationParams(
            page=page,
            page_size=page_size,
        ),
        is_active=is_active,
    )


# ==================================================
# ADD ORGANIZATION MEMBER
# ==================================================

@router.post(
    "/{organization_id}/members",
    response_model=OrganizationMemberResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add organization member",
)
def add_organization_member(
    payload: OrganizationMemberCreate,
    organization_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):

    service = OrganizationService(db)

    return service.add_member(
        organization_id=organization_id,
        payload=payload,
    )


# ==================================================
# UPDATE ORGANIZATION MEMBER
# ==================================================

@router.patch(
    "/{organization_id}/members/{user_id}",
    response_model=OrganizationMemberResponse,
    summary="Update organization member",
)
def update_organization_member(
    payload: OrganizationMemberUpdate,
    organization_id: int = Path(..., gt=0),
    user_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):

    service = OrganizationService(db)

    return service.update_member(
        organization_id=organization_id,
        user_id=user_id,
        payload=payload,
    )


# ==================================================
# DEACTIVATE ORGANIZATION MEMBER
# ==================================================

@router.delete(
    "/{organization_id}/members/{user_id}",
    response_model=MessageResponse,
    summary="Deactivate organization member",
)
def deactivate_organization_member(
    organization_id: int = Path(..., gt=0),
    user_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):

    service = OrganizationService(db)

    return service.deactivate_member(
        organization_id=organization_id,
        user_id=user_id,
    )
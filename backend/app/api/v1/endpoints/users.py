from fastapi import APIRouter, Depends

from app.api.dependencies import (
    get_current_user,
    require_roles,
)

from app.models.user import User, UserRole
from app.schemas.user import UserResponse

router = APIRouter()

@router.get(
    "/me",
    response_model=UserResponse,
)
def get_my_profile(
    current_user: User = Depends(
        get_current_user
    ),
):

    return current_user

@router.get("/admin-check")
def admin_check(
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):

    return {
        "message": "Hak akses administrator valid",
        "user": current_user.name,
        "role": current_user.role.value,
    }

@router.get("/organization-check")
def organization_check(
    current_user: User = Depends(
        require_roles(UserRole.ORGANIZATION)
    ),
):

    return {
        "message": "Hak akses organisasi valid",
        "user": current_user.name,
        "role": current_user.role.value,
    }

@router.get("/student-check")
def student_check(
    current_user: User = Depends(
        require_roles(UserRole.STUDENT)
    ),
):

    return {
        "message": "Hak akses mahasiswa valid",
        "user": current_user.name,
        "role": current_user.role.value,
    }
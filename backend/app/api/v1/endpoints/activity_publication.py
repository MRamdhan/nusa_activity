
from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.api.dependencies import require_roles
from app.database.session import get_db

from app.models.user import User, UserRole

from app.schemas.activity import (
    ActivityResponse,
    ActivityReject,
    ActivityWorkflowAction,
)

from app.services.activity_publication_service import (
    ActivityPublicationService,
)


router = APIRouter()


# ==================================================
# SUBMIT ACTIVITY
# ==================================================

@router.post(
    "/{activity_id}/submit",
    response_model=ActivityResponse,
    summary="Submit activity for review",
)
def submit_activity(
    payload: ActivityWorkflowAction,
    activity_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ORGANIZATION)
    ),
):

    return ActivityPublicationService(db).submit_activity(
        activity_id=activity_id,
        payload=payload,
        current_user=current_user,
    )


# ==================================================
# APPROVE ACTIVITY
# ==================================================

@router.post(
    "/{activity_id}/approve",
    response_model=ActivityResponse,
    summary="Approve pending activity",
)
def approve_activity(
    payload: ActivityWorkflowAction,
    activity_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):

    return ActivityPublicationService(db).approve_activity(
        activity_id=activity_id,
        payload=payload,
        current_user=current_user,
    )


# ==================================================
# REJECT ACTIVITY
# ==================================================

@router.post(
    "/{activity_id}/reject",
    response_model=ActivityResponse,
    summary="Reject pending activity",
)
def reject_activity(
    payload: ActivityReject,
    activity_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):

    return ActivityPublicationService(db).reject_activity(
        activity_id=activity_id,
        payload=payload,
        current_user=current_user,
    )


# ==================================================
# REVISE ACTIVITY
# ==================================================

@router.post(
    "/{activity_id}/revise",
    response_model=ActivityResponse,
    summary="Return rejected activity to draft",
)
def revise_activity(
    payload: ActivityWorkflowAction,
    activity_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(
            UserRole.ADMIN,
            UserRole.ORGANIZATION,
        )
    ),
):

    return ActivityPublicationService(db).revise_activity(
        activity_id=activity_id,
        payload=payload,
        current_user=current_user,
    )


# ==================================================
# DIRECT PUBLISH
# ==================================================

@router.post(
    "/{activity_id}/publish",
    response_model=ActivityResponse,
    summary="Publish draft directly by administrator",
)
def publish_activity(
    payload: ActivityWorkflowAction,
    activity_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):

    return ActivityPublicationService(db).publish_activity(
        activity_id=activity_id,
        payload=payload,
        current_user=current_user,
    )


# ==================================================
# COMPLETE ACTIVITY
# ==================================================

@router.post(
    "/{activity_id}/complete",
    response_model=ActivityResponse,
    summary="Complete ended activity",
)
def complete_activity(
    payload: ActivityWorkflowAction,
    activity_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):

    return ActivityPublicationService(db).complete_activity(
        activity_id=activity_id,
        payload=payload,
        current_user=current_user,
    )


# ==================================================
# CANCEL ACTIVITY
# ==================================================

@router.post(
    "/{activity_id}/cancel",
    response_model=ActivityResponse,
    summary="Cancel published activity",
)
def cancel_activity(
    payload: ActivityWorkflowAction,
    activity_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):

    return ActivityPublicationService(db).cancel_activity(
        activity_id=activity_id,
        payload=payload,
        current_user=current_user,
    )

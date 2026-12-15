
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from app.models.activity import Activity
from app.models.activity_enums import (
    ActivityMode,
    ActivityStatus,
)
from app.models.user import User, UserRole

from app.schemas.activity import (
    ActivityReject,
    ActivityWorkflowAction,
)

from app.services.activity_service import ActivityService


class ActivityPublicationService(ActivityService):

    # ==================================================
    # VALIDATE CURRENT STATUS
    # ==================================================

    @staticmethod
    def _validate_status(
        activity: Activity,
        expected_status: ActivityStatus,
    ) -> None:

        if activity.status != expected_status:

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    f"Activity must have "
                    f"{expected_status.value} status"
                ),
            )

    # ==================================================
    # VALIDATE ORGANIZATION ROLE
    # ==================================================

    @staticmethod
    def _validate_organization_role(
        current_user: User,
    ) -> None:

        if (
            not current_user.is_active
            or current_user.role != UserRole.ORGANIZATION
        ):

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Organization access required",
            )

    # ==================================================
    # VALIDATE PUBLICATION REQUIREMENTS
    # ==================================================

    def _validate_publication_requirements(
        self,
        activity: Activity,
        current_user: User,
    ) -> None:

        self._validate_category(
            activity.category_id
        )

        self._validate_organization(
            organization_id=activity.organization_id,
            current_user=current_user,
            require_verified=True,
        )

        self._validate_update_data(
            activity=activity,
            data={},
        )

        now = self._utc_now()

        if activity.start_date <= now:

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Activity start date must be in the future",
            )

        if activity.registration_end <= now:

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Activity registration has ended",
            )

        if activity.activity_mode in (
            ActivityMode.ONLINE,
            ActivityMode.HYBRID,
        ):

            if not activity.meeting_url:

                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=(
                        "Meeting URL is required for "
                        "online or hybrid activities"
                    ),
                )

    # ==================================================
    # APPLY STATUS TRANSITION
    # ==================================================

    def _apply_transition(
        self,
        activity: Activity,
        current_user: User,
        new_status: ActivityStatus,
        notes: str | None = None,
        extra_data: dict | None = None,
    ) -> Activity:

        previous_status = activity.status

        data = {
            **(extra_data or {}),
            "status": new_status,
            "updated_by": current_user.id,
        }

        activity = self.repository.update(
            activity=activity,
            data=data,
        )

        self.repository.create_status_history(
            activity_id=activity.id,
            changed_by=current_user.id,
            previous_status=previous_status,
            new_status=new_status,
            notes=notes,
        )

        self.db.refresh(activity)

        self.db.commit()

        return activity

    # ==================================================
    # EXECUTE TRANSITION
    # ==================================================

    def _execute_transition(
        self,
        activity_id: int,
        current_user: User,
        action: str,
        notes: str | None = None,
        rejection_reason: str | None = None,
    ) -> Activity:

        try:

            if action == "submit":

                self._validate_organization_role(
                    current_user
                )

            elif action == "revise":

                self._validate_management_role(
                    current_user
                )

            else:

                self._validate_admin(
                    current_user
                )

            activity = self.get_activity(
                activity_id=activity_id,
                current_user=current_user,
                for_update=True,
            )

            now = self._utc_now()

            # SUBMIT: DRAFT -> PENDING

            if action == "submit":

                self._validate_status(
                    activity,
                    ActivityStatus.DRAFT,
                )

                self._validate_publication_requirements(
                    activity,
                    current_user,
                )

                return self._apply_transition(
                    activity=activity,
                    current_user=current_user,
                    new_status=ActivityStatus.PENDING,
                    notes=notes or "Submitted for review",
                    extra_data={
                        "reviewed_by": None,
                        "reviewed_at": None,
                        "rejection_reason": None,
                        "published_at": None,
                    },
                )

            # APPROVE: PENDING -> PUBLISHED

            if action == "approve":

                self._validate_status(
                    activity,
                    ActivityStatus.PENDING,
                )

                self._validate_publication_requirements(
                    activity,
                    current_user,
                )

                return self._apply_transition(
                    activity=activity,
                    current_user=current_user,
                    new_status=ActivityStatus.PUBLISHED,
                    notes=notes or "Approved by administrator",
                    extra_data={
                        "reviewed_by": current_user.id,
                        "reviewed_at": now,
                        "published_at": now,
                        "rejection_reason": None,
                    },
                )

            # REJECT: PENDING -> REJECTED

            if action == "reject":

                self._validate_status(
                    activity,
                    ActivityStatus.PENDING,
                )

                if not rejection_reason:

                    raise HTTPException(
                        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                        detail="Rejection reason is required",
                    )

                return self._apply_transition(
                    activity=activity,
                    current_user=current_user,
                    new_status=ActivityStatus.REJECTED,
                    notes=rejection_reason,
                    extra_data={
                        "reviewed_by": current_user.id,
                        "reviewed_at": now,
                        "rejection_reason": rejection_reason,
                        "published_at": None,
                    },
                )

            # REVISE: REJECTED -> DRAFT

            if action == "revise":

                self._validate_status(
                    activity,
                    ActivityStatus.REJECTED,
                )

                return self._apply_transition(
                    activity=activity,
                    current_user=current_user,
                    new_status=ActivityStatus.DRAFT,
                    notes=notes or "Returned to draft for revision",
                    extra_data={
                        "reviewed_by": None,
                        "reviewed_at": None,
                        "rejection_reason": None,
                        "published_at": None,
                    },
                )

            # DIRECT PUBLISH: DRAFT -> PUBLISHED

            if action == "publish":

                self._validate_status(
                    activity,
                    ActivityStatus.DRAFT,
                )

                self._validate_publication_requirements(
                    activity,
                    current_user,
                )

                return self._apply_transition(
                    activity=activity,
                    current_user=current_user,
                    new_status=ActivityStatus.PUBLISHED,
                    notes=notes or "Published directly by administrator",
                    extra_data={
                        "reviewed_by": current_user.id,
                        "reviewed_at": now,
                        "published_at": now,
                        "rejection_reason": None,
                    },
                )

            # COMPLETE: PUBLISHED -> COMPLETED

            if action == "complete":

                self._validate_status(
                    activity,
                    ActivityStatus.PUBLISHED,
                )

                if activity.end_date > now:

                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Activity has not ended yet",
                    )

                return self._apply_transition(
                    activity=activity,
                    current_user=current_user,
                    new_status=ActivityStatus.COMPLETED,
                    notes=notes or "Activity completed",
                )

            # CANCEL: PUBLISHED -> CANCELLED

            if action == "cancel":

                self._validate_status(
                    activity,
                    ActivityStatus.PUBLISHED,
                )

                if not notes or len(notes.strip()) < 5:

                    raise HTTPException(
                        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                        detail="Cancellation reason is required",
                    )

                return self._apply_transition(
                    activity=activity,
                    current_user=current_user,
                    new_status=ActivityStatus.CANCELLED,
                    notes=notes,
                )

            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid publication action",
            )

        except IntegrityError as exc:

            self.db.rollback()

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Activity publication data conflict",
            ) from exc

        except Exception:

            self.db.rollback()

            raise

    # ==================================================
    # PUBLIC SERVICE METHODS
    # ==================================================

    def submit_activity(
        self,
        activity_id: int,
        payload: ActivityWorkflowAction,
        current_user: User,
    ) -> Activity:

        return self._execute_transition(
            activity_id=activity_id,
            current_user=current_user,
            action="submit",
            notes=payload.notes,
        )

    def approve_activity(
        self,
        activity_id: int,
        payload: ActivityWorkflowAction,
        current_user: User,
    ) -> Activity:

        return self._execute_transition(
            activity_id=activity_id,
            current_user=current_user,
            action="approve",
            notes=payload.notes,
        )

    def reject_activity(
        self,
        activity_id: int,
        payload: ActivityReject,
        current_user: User,
    ) -> Activity:

        return self._execute_transition(
            activity_id=activity_id,
            current_user=current_user,
            action="reject",
            rejection_reason=payload.rejection_reason,
        )

    def revise_activity(
        self,
        activity_id: int,
        payload: ActivityWorkflowAction,
        current_user: User,
    ) -> Activity:

        return self._execute_transition(
            activity_id=activity_id,
            current_user=current_user,
            action="revise",
            notes=payload.notes,
        )

    def publish_activity(
        self,
        activity_id: int,
        payload: ActivityWorkflowAction,
        current_user: User,
    ) -> Activity:

        return self._execute_transition(
            activity_id=activity_id,
            current_user=current_user,
            action="publish",
            notes=payload.notes,
        )

    def complete_activity(
        self,
        activity_id: int,
        payload: ActivityWorkflowAction,
        current_user: User,
    ) -> Activity:

        return self._execute_transition(
            activity_id=activity_id,
            current_user=current_user,
            action="complete",
            notes=payload.notes,
        )

    def cancel_activity(
        self,
        activity_id: int,
        payload: ActivityWorkflowAction,
        current_user: User,
    ) -> Activity:

        return self._execute_transition(
            activity_id=activity_id,
            current_user=current_user,
            action="cancel",
            notes=payload.notes,
        )


from datetime import datetime, timezone
from math import ceil
from uuid import uuid4

from fastapi import HTTPException, status
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.activity import Activity
from app.models.activity_enums import ActivityStatus
from app.models.user import User, UserRole

from app.repositories.activity_repository import (
    ActivityRepository,
)
from app.repositories.organization_repository import (
    OrganizationRepository,
)

from app.schemas.activity import (
    ActivityCreate,
    ActivityUpdate,
    ActivityFilter,
    ActivityResponse,
    ActivityPublicResponse,
)
from app.schemas.common import (
    PaginationParams,
    PaginatedResponse,
    MessageResponse,
)
from app.schemas.activity_status_history import (
    ActivityStatusHistoryResponse,
)

from app.utils.slug import generate_slug


class ActivityService:

    def __init__(self, db: Session):
        self.db = db
        self.repository = ActivityRepository(db)
        self.organization_repository = (
            OrganizationRepository(db)
        )

    # ==================================================
    # UTC DATETIME
    # ==================================================

    @staticmethod
    def _utc_now() -> datetime:

        return datetime.now(timezone.utc).replace(
            tzinfo=None,
            microsecond=0,
        )

    # ==================================================
    # PAGINATION
    # ==================================================

    def _paginate(
        self,
        items: list,
        total: int,
        pagination: PaginationParams,
        response_schema,
    ):

        total_pages = ceil(
            total / pagination.page_size
        )

        return PaginatedResponse[response_schema](
            items=[
                response_schema.model_validate(item)
                for item in items
            ],
            total=total,
            page=pagination.page,
            page_size=pagination.page_size,
            total_pages=total_pages,
            has_next=pagination.page < total_pages,
            has_previous=(
                pagination.page > 1
                and total_pages > 0
            ),
        )

    # ==================================================
    # VALIDATE MANAGEMENT ROLE
    # ==================================================

    def _validate_management_role(
        self,
        current_user: User,
    ) -> None:

        if not current_user.is_active:

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Inactive user cannot manage activities",
            )

        if current_user.role not in (
            UserRole.ADMIN,
            UserRole.ORGANIZATION,
        ):

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot manage activities",
            )

    # ==================================================
    # VALIDATE ADMIN ROLE
    # ==================================================

    def _validate_admin(
        self,
        current_user: User,
    ) -> None:

        if (
            not current_user.is_active
            or current_user.role != UserRole.ADMIN
        ):

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Administrator access required",
            )

    # ==================================================
    # VALIDATE CATEGORY
    # ==================================================

    def _validate_category(
        self,
        category_id: int,
    ):

        category = self.repository.get_category_by_id(
            category_id
        )

        if category is None:

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found",
            )

        if not category.is_active:

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Category is inactive",
            )

        return category

    # ==================================================
    # VALIDATE ORGANIZATION
    # ==================================================

    def _validate_organization(
        self,
        organization_id: int | None,
        current_user: User,
        require_verified: bool = False,
    ):

        self._validate_management_role(
            current_user
        )

        if organization_id is None:

            if current_user.role == UserRole.ADMIN:
                return None

            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Organization is required",
            )

        organization = (
            self.repository.get_organization_by_id(
                organization_id
            )
        )

        if organization is None:

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Organization not found",
            )

        if current_user.role == UserRole.ORGANIZATION:

            has_membership = (
                self.organization_repository
                .has_active_membership(
                    organization_id=organization_id,
                    user_id=current_user.id,
                )
            )

            if not has_membership:

                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Active organization membership required",
                )

        if not organization.is_active:

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Organization is inactive",
            )

        if (
            require_verified
            and not organization.is_verified
        ):

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Organization is not verified",
            )

        return organization

    # ==================================================
    # VALIDATE ACTIVITY ACCESS
    # ==================================================

    def _validate_activity_access(
        self,
        activity: Activity,
        current_user: User,
    ) -> None:

        self._validate_management_role(
            current_user
        )

        if current_user.role == UserRole.ADMIN:
            return

        has_access = (
            self.repository.has_activity_access(
                activity_id=activity.id,
                user_id=current_user.id,
            )
        )

        if not has_access:

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot manage this activity",
            )

    # ==================================================
    # GENERATE UNIQUE SLUG
    # ==================================================

    def _generate_unique_slug(
        self,
        title: str,
    ) -> str:

        base_slug = generate_slug(
            title,
            max_length=280,
        )

        if not base_slug:

            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Title cannot generate a valid slug",
            )

        existing = self.repository.get_by_slug(
            base_slug,
            include_deleted=True,
        )

        if existing is None:
            return base_slug

        for _ in range(10):

            suffix = uuid4().hex[:8]

            slug = (
                f"{base_slug[:271].rstrip('-')}-{suffix}"
            )

            existing = self.repository.get_by_slug(
                slug,
                include_deleted=True,
            )

            if existing is None:
                return slug

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Unable to generate a unique activity slug",
        )

    # ==================================================
    # GET INTERNAL ACTIVITY
    # ==================================================

    def get_activity(
        self,
        activity_id: int,
        current_user: User,
        include_deleted: bool = False,
        for_update: bool = False,
    ) -> Activity:

        self._validate_management_role(
            current_user
        )

        if include_deleted:
            self._validate_admin(current_user)

        activity = self.repository.get_by_id(
            activity_id=activity_id,
            include_deleted=include_deleted,
            for_update=for_update,
        )

        if activity is None:

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Activity not found",
            )

        self._validate_activity_access(
            activity,
            current_user,
        )

        return activity

    # ==================================================
    # GET PUBLIC ACTIVITY
    # ==================================================

    def get_public_activity(
        self,
        activity_id: int,
    ) -> Activity:

        activity = self.repository.get_public_by_id(
            activity_id
        )

        if activity is None:

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Activity not found",
            )

        return activity

    # ==================================================
    # GET PUBLIC ACTIVITY BY SLUG
    # ==================================================

    def get_public_activity_by_slug(
        self,
        slug: str,
    ) -> Activity:

        activity = self.repository.get_public_by_slug(
            slug
        )

        if activity is None:

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Activity not found",
            )

        return activity

    # ==================================================
    # GET PUBLIC ACTIVITIES
    # ==================================================

    def get_public_activities(
        self,
        pagination: PaginationParams,
        filters: ActivityFilter,
    ) -> PaginatedResponse[ActivityPublicResponse]:

        items, total = self.repository.get_public(
            filters=filters,
            offset=pagination.offset,
            limit=pagination.limit,
        )

        return self._paginate(
            items=items,
            total=total,
            pagination=pagination,
            response_schema=ActivityPublicResponse,
        )

    # ==================================================
    # GET ALL ACTIVITIES - ADMIN
    # ==================================================

    def get_all_activities(
        self,
        pagination: PaginationParams,
        filters: ActivityFilter,
        current_user: User,
        include_deleted: bool = False,
    ) -> PaginatedResponse[ActivityResponse]:

        self._validate_admin(
            current_user
        )

        items, total = self.repository.get_all(
            filters=filters,
            offset=pagination.offset,
            limit=pagination.limit,
            include_deleted=include_deleted,
        )

        return self._paginate(
            items=items,
            total=total,
            pagination=pagination,
            response_schema=ActivityResponse,
        )

    # ==================================================
    # GET MY ORGANIZATION ACTIVITIES
    # ==================================================

    def get_my_activities(
        self,
        pagination: PaginationParams,
        filters: ActivityFilter,
        current_user: User,
    ) -> PaginatedResponse[ActivityResponse]:

        if (
            not current_user.is_active
            or current_user.role != UserRole.ORGANIZATION
        ):

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Organization access required",
            )

        items, total = self.repository.get_by_user_id(
            user_id=current_user.id,
            filters=filters,
            offset=pagination.offset,
            limit=pagination.limit,
        )

        return self._paginate(
            items=items,
            total=total,
            pagination=pagination,
            response_schema=ActivityResponse,
        )

    # ==================================================
    # CREATE ACTIVITY
    # ==================================================

    def create_activity(
        self,
        payload: ActivityCreate,
        current_user: User,
    ) -> Activity:

        self._validate_management_role(
            current_user
        )

        self._validate_category(
            payload.category_id
        )

        organization = self._validate_organization(
            organization_id=payload.organization_id,
            current_user=current_user,
        )

        slug = self._generate_unique_slug(
            payload.title
        )

        data = payload.model_dump()

        data.update(
            {
                "slug": slug,
                "created_by": current_user.id,
                "status": ActivityStatus.DRAFT,
            }
        )

        if organization is not None:

            data["organizer_name"] = (
                organization.name
            )

        try:

            activity = self.repository.create(
                data
            )

            self.repository.create_status_history(
                activity_id=activity.id,
                changed_by=current_user.id,
                previous_status=None,
                new_status=ActivityStatus.DRAFT,
                notes="Activity created",
            )

            self.db.refresh(activity)

            self.db.commit()

            return activity

        except IntegrityError as exc:

            self.db.rollback()

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Activity data conflicts with existing data",
            ) from exc

        except Exception:

            self.db.rollback()

            raise

    # ==================================================
    # VALIDATE MERGED UPDATE DATA
    # ==================================================

    def _validate_update_data(
        self,
        activity: Activity,
        data: dict,
    ) -> ActivityCreate:

        merged_data = {
            field: getattr(activity, field)
            for field in ActivityCreate.model_fields
        }

        merged_data.update(data)

        datetime_fields = (
            "start_date",
            "end_date",
            "registration_start",
            "registration_end",
        )

        for field in datetime_fields:

            value = merged_data[field]

            if value.tzinfo is None:

                merged_data[field] = value.replace(
                    tzinfo=timezone.utc
                )

        try:

            return ActivityCreate.model_validate(
                merged_data
            )

        except ValidationError as exc:

            errors = exc.errors(
                include_url=False,
                include_context=False,
                include_input=False,
            )

            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=errors,
            ) from exc

    # ==================================================
    # UPDATE ACTIVITY
    # ==================================================

    def update_activity(
        self,
        activity_id: int,
        payload: ActivityUpdate,
        current_user: User,
    ) -> Activity:

        try:

            activity = self.get_activity(
                activity_id=activity_id,
                current_user=current_user,
                for_update=True,
            )

            if activity.status != ActivityStatus.DRAFT:

                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Only draft activities can be updated",
                )

            data = payload.model_dump(
                exclude_unset=True
            )

            if not data:

                self.db.commit()

                return activity

            self._validate_category(
                data.get(
                    "category_id",
                    activity.category_id,
                )
            )

            organization = self._validate_organization(
                organization_id=activity.organization_id,
                current_user=current_user,
            )

            if organization is not None:

                data["organizer_name"] = (
                    organization.name
                )

            validated = self._validate_update_data(
                activity=activity,
                data=data,
            )

            validated_data = validated.model_dump()

            data = {
                field: validated_data[field]
                for field in data
            }

            data["updated_by"] = current_user.id

            activity = self.repository.update(
                activity=activity,
                data=data,
            )

            self.db.refresh(activity)

            self.db.commit()

            return activity

        except IntegrityError as exc:

            self.db.rollback()

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Activity data conflicts with existing data",
            ) from exc

        except Exception:

            self.db.rollback()

            raise

    # ==================================================
    # SOFT DELETE ACTIVITY
    # ==================================================

    def delete_activity(
        self,
        activity_id: int,
        current_user: User,
    ) -> MessageResponse:

        try:

            activity = self.get_activity(
                activity_id=activity_id,
                current_user=current_user,
                for_update=True,
            )

            if activity.status != ActivityStatus.DRAFT:

                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Only draft activities can be deleted",
                )

            self.repository.soft_delete(
                activity=activity,
                deleted_at=self._utc_now(),
                updated_by=current_user.id,
            )

            self.db.commit()

            return MessageResponse(
                message="Activity deleted successfully"
            )

        except Exception:

            self.db.rollback()

            raise

    # ==================================================
    # GET ACTIVITY STATUS HISTORIES
    # ==================================================

    def get_status_histories(
        self,
        activity_id: int,
        pagination: PaginationParams,
        current_user: User,
        include_deleted: bool = False,
    ) -> PaginatedResponse[ActivityStatusHistoryResponse]:

        self.get_activity(
            activity_id=activity_id,
            current_user=current_user,
            include_deleted=include_deleted,
        )

        items, total = (
            self.repository.get_status_histories(
                activity_id=activity_id,
                offset=pagination.offset,
                limit=pagination.limit,
            )
        )

        return self._paginate(
            items=items,
            total=total,
            pagination=pagination,
            response_schema=ActivityStatusHistoryResponse,
        )

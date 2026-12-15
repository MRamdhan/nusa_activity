
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    func,
    or_,
    select,
)
from sqlalchemy.orm import Session

from app.models.activity import Activity
from app.models.activity_enums import ActivityStatus
from app.models.activity_status_history import (
    ActivityStatusHistory,
)
from app.models.category import Category
from app.models.organization import Organization
from app.models.organization_member import OrganizationMember
from app.models.user import User, UserRole

from app.schemas.activity import ActivityFilter


class ActivityRepository:

    def __init__(self, db: Session):
        self.db = db

    # ==================================================
    # GET ACTIVITY BY ID
    # ==================================================

    def get_by_id(
        self,
        activity_id: int,
        include_deleted: bool = False,
        for_update: bool = False,
    ) -> Activity | None:

        statement = select(Activity).where(
            Activity.id == activity_id
        )

        if not include_deleted:
            statement = statement.where(
                Activity.deleted_at.is_(None)
            )

        if for_update:
            statement = (
                statement
                .with_for_update()
                .execution_options(populate_existing=True)
            )

        return self.db.scalar(statement)

    # ==================================================
    # GET ACTIVITY BY SLUG
    # ==================================================

    def get_by_slug(
        self,
        slug: str,
        include_deleted: bool = False,
    ) -> Activity | None:

        statement = select(Activity).where(
            Activity.slug == slug
        )

        if not include_deleted:
            statement = statement.where(
                Activity.deleted_at.is_(None)
            )

        return self.db.scalar(statement)

    # ==================================================
    # PUBLIC VISIBILITY FILTERS
    # ==================================================

    def _public_filters(self) -> list:

        return [
            Activity.deleted_at.is_(None),

            Activity.status == ActivityStatus.PUBLISHED,

            Activity.published_at.is_not(None),
        ]

    # ==================================================
    # GET PUBLIC ACTIVITY DETAIL
    # ==================================================

    def get_public_by_id(
        self,
        activity_id: int,
    ) -> Activity | None:

        statement = select(Activity).where(
            Activity.id == activity_id,
            *self._public_filters(),
        )

        return self.db.scalar(statement)

    def get_public_by_slug(
        self,
        slug: str,
    ) -> Activity | None:

        statement = select(Activity).where(
            Activity.slug == slug,
            *self._public_filters(),
        )

        return self.db.scalar(statement)

    # ==================================================
    # BUILD QUERY FILTERS
    # ==================================================

    def _build_filters(
        self,
        filters: ActivityFilter,
        include_deleted: bool = False,
        public_only: bool = False,
    ) -> list:

        conditions = []

        if public_only:
            conditions.extend(
                self._public_filters()
            )

        elif not include_deleted:
            conditions.append(
                Activity.deleted_at.is_(None)
            )

        if filters.search and filters.search.strip():

            keyword = filters.search.strip()

            conditions.append(
                or_(
                    Activity.title.contains(
                        keyword,
                        autoescape=True,
                    ),
                    Activity.description.contains(
                        keyword,
                        autoescape=True,
                    ),
                    Activity.organizer_name.contains(
                        keyword,
                        autoescape=True,
                    ),
                    Activity.location.contains(
                        keyword,
                        autoescape=True,
                    ),
                )
            )

        if filters.category_id is not None:
            conditions.append(
                Activity.category_id == filters.category_id
            )

        if filters.organization_id is not None:
            conditions.append(
                Activity.organization_id
                == filters.organization_id
            )

        if filters.activity_mode is not None:
            conditions.append(
                Activity.activity_mode
                == filters.activity_mode
            )

        if filters.status is not None:
            conditions.append(
                Activity.status == filters.status
            )

        if filters.is_free is True:
            conditions.append(
                Activity.price == Decimal("0.00")
            )

        elif filters.is_free is False:
            conditions.append(
                Activity.price > Decimal("0.00")
            )

        if filters.start_from is not None:
            conditions.append(
                Activity.start_date >= filters.start_from
            )

        if filters.start_until is not None:
            conditions.append(
                Activity.start_date <= filters.start_until
            )

        return conditions

    # ==================================================
    # PAGINATION QUERY
    # ==================================================

    def _paginate(
        self,
        conditions: list,
        offset: int = 0,
        limit: int = 10,
        public_order: bool = False,
    ) -> tuple[list[Activity], int]:

        count_statement = (
            select(func.count(Activity.id))
            .where(*conditions)
        )

        total = self.db.scalar(
            count_statement
        ) or 0

        statement = select(Activity).where(
            *conditions
        )

        if public_order:
            statement = statement.order_by(
                Activity.start_date.asc(),
                Activity.id.asc(),
            )

        else:
            statement = statement.order_by(
                Activity.created_at.desc(),
                Activity.id.desc(),
            )

        statement = (
            statement
            .offset(offset)
            .limit(limit)
        )

        activities = list(
            self.db.scalars(statement).all()
        )

        return activities, total

    # ==================================================
    # GET ALL ACTIVITIES
    # ==================================================

    def get_all(
        self,
        filters: ActivityFilter,
        offset: int = 0,
        limit: int = 10,
        include_deleted: bool = False,
    ) -> tuple[list[Activity], int]:

        conditions = self._build_filters(
            filters=filters,
            include_deleted=include_deleted,
        )

        return self._paginate(
            conditions=conditions,
            offset=offset,
            limit=limit,
        )

    # ==================================================
    # GET PUBLIC ACTIVITIES
    # ==================================================

    def get_public(
        self,
        filters: ActivityFilter,
        offset: int = 0,
        limit: int = 10,
    ) -> tuple[list[Activity], int]:

        conditions = self._build_filters(
            filters=filters,
            public_only=True,
        )

        return self._paginate(
            conditions=conditions,
            offset=offset,
            limit=limit,
            public_order=True,
        )

    # ==================================================
    # ACTIVE ORGANIZATION MEMBERSHIP QUERY
    # ==================================================

    def _active_membership_query(
        self,
        user_id: int,
    ):

        return (
            select(OrganizationMember.id)

            .join(
                Organization,
                Organization.id
                == OrganizationMember.organization_id,
            )

            .join(
                User,
                User.id == OrganizationMember.user_id,
            )

            .where(
                OrganizationMember.user_id == user_id,

                OrganizationMember.organization_id
                == Activity.organization_id,

                OrganizationMember.is_active.is_(True),

                Organization.is_active.is_(True),

                User.is_active.is_(True),

                User.role == UserRole.ORGANIZATION,
            )

            .correlate(Activity)

            .exists()
        )

    # ==================================================
    # GET MY ORGANIZATION ACTIVITIES
    # ==================================================

    def get_by_user_id(
        self,
        user_id: int,
        filters: ActivityFilter,
        offset: int = 0,
        limit: int = 10,
    ) -> tuple[list[Activity], int]:

        conditions = self._build_filters(
            filters=filters,
            include_deleted=False,
        )

        conditions.append(
            self._active_membership_query(user_id)
        )

        return self._paginate(
            conditions=conditions,
            offset=offset,
            limit=limit,
        )

    # ==================================================
    # CHECK ACTIVITY OWNERSHIP
    # ==================================================

    def has_activity_access(
        self,
        activity_id: int,
        user_id: int,
    ) -> bool:

        statement = select(Activity.id).where(
            Activity.id == activity_id,

            Activity.deleted_at.is_(None),

            self._active_membership_query(user_id),
        )

        return self.db.scalar(statement) is not None

    # ==================================================
    # GET RELATED CATEGORY
    # ==================================================

    def get_category_by_id(
        self,
        category_id: int,
    ) -> Category | None:

        statement = select(Category).where(
            Category.id == category_id
        )

        return self.db.scalar(statement)

    # ==================================================
    # GET RELATED ORGANIZATION
    # ==================================================

    def get_organization_by_id(
        self,
        organization_id: int,
    ) -> Organization | None:

        statement = select(Organization).where(
            Organization.id == organization_id
        )

        return self.db.scalar(statement)

    # ==================================================
    # CREATE ACTIVITY
    # ==================================================

    def create(
        self,
        data: dict,
    ) -> Activity:

        activity = Activity(**data)

        self.db.add(activity)

        self.db.flush()

        return activity

    # ==================================================
    # UPDATE ACTIVITY
    # ==================================================

    def update(
        self,
        activity: Activity,
        data: dict,
    ) -> Activity:

        for field, value in data.items():

            setattr(
                activity,
                field,
                value,
            )

        self.db.flush()

        return activity

    # ==================================================
    # SOFT DELETE ACTIVITY
    # ==================================================

    def soft_delete(
        self,
        activity: Activity,
        deleted_at: datetime,
        updated_by: int,
    ) -> Activity:

        activity.deleted_at = deleted_at

        activity.updated_by = updated_by

        self.db.flush()

        return activity

    # ==================================================
    # CREATE STATUS HISTORY
    # ==================================================

    def create_status_history(
        self,
        activity_id: int,
        changed_by: int | None,
        previous_status: ActivityStatus | None,
        new_status: ActivityStatus,
        notes: str | None = None,
    ) -> ActivityStatusHistory:

        history = ActivityStatusHistory(
            activity_id=activity_id,
            changed_by=changed_by,
            previous_status=previous_status,
            new_status=new_status,
            notes=notes,
        )

        self.db.add(history)

        self.db.flush()

        return history

    # ==================================================
    # GET STATUS HISTORY
    # ==================================================

    def get_status_histories(
        self,
        activity_id: int,
        offset: int = 0,
        limit: int = 10,
    ) -> tuple[list[ActivityStatusHistory], int]:

        conditions = [
            ActivityStatusHistory.activity_id == activity_id
        ]

        count_statement = (
            select(
                func.count(ActivityStatusHistory.id)
            )
            .where(*conditions)
        )

        total = self.db.scalar(
            count_statement
        ) or 0

        statement = (
            select(ActivityStatusHistory)
            .where(*conditions)
            .order_by(
                ActivityStatusHistory.created_at.desc(),
                ActivityStatusHistory.id.desc(),
            )
            .offset(offset)
            .limit(limit)
        )

        histories = list(
            self.db.scalars(statement).all()
        )

        return histories, total

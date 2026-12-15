
from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database.session import SessionLocal

from app.models.activity import Activity
from app.models.activity_enums import (
    ActivityMode,
    ActivityStatus,
)
from app.models.activity_status_history import (
    ActivityStatusHistory,
)
from app.models.category import Category
from app.models.organization import Organization
from app.models.organization_member import OrganizationMember
from app.models.user import User, UserRole

from app.repositories.activity_repository import (
    ActivityRepository,
)

from app.schemas.activity import (
    ActivityFilter,
    ActivityResponse,
    ActivityPublicResponse,
)

from app.schemas.activity_status_history import (
    ActivityStatusHistoryResponse,
)


PASSED = 0


def success(message):
    global PASSED

    PASSED += 1

    print(f"[PASS] {message}")


def utc_now():
    return datetime.now(timezone.utc).replace(
        tzinfo=None,
        microsecond=0,
    )


def get_counts(db: Session):

    activities = db.scalar(
        select(func.count(Activity.id))
    )

    histories = db.scalar(
        select(func.count(ActivityStatusHistory.id))
    )

    return activities, histories


def run_tests(db: Session):

    repository = ActivityRepository(db)

    # ==================================================
    # PREPARE TEST DATA
    # ==================================================

    category = db.scalar(
        select(Category)
        .where(Category.is_active.is_(True))
        .order_by(Category.id)
        .limit(1)
    )

    admin = db.scalar(
        select(User)
        .where(
            User.role == UserRole.ADMIN,
            User.is_active.is_(True),
        )
        .limit(1)
    )

    student = db.scalar(
        select(User)
        .where(
            User.role == UserRole.STUDENT,
            User.is_active.is_(True),
        )
        .limit(1)
    )

    membership = db.execute(
        select(
            OrganizationMember,
            Organization,
            User,
        )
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
            OrganizationMember.is_active.is_(True),
            Organization.is_active.is_(True),
            Organization.is_verified.is_(True),
            User.role == UserRole.ORGANIZATION,
            User.is_active.is_(True),
        )
        .limit(1)
    ).first()

    assert category is not None, (
        "Active category not found"
    )

    assert admin is not None, (
        "Active administrator not found"
    )

    assert student is not None, (
        "Active student not found"
    )

    assert membership is not None, (
        "Active verified organization membership not found"
    )

    member, organization, organization_user = membership

    suffix = uuid4().hex[:8]

    test_keyword = f"RepositoryTest-{suffix}"

    print("Category ID:", category.id)
    print("Organization ID:", organization.id)
    print("Organization user ID:", organization_user.id)
    print("Admin ID:", admin.id)
    print("Student ID:", student.id)
    print()

    data = {
        "category_id": category.id,
        "organization_id": organization.id,
        "created_by": organization_user.id,
        "title": f"{test_keyword} AI Seminar",
        "slug": f"repository-test-{suffix}",
        "description": (
            "Activity repository testing for NusaActivity"
        ),
        "organizer_name": organization.name,
        "requirements": "Active student",
        "benefits": "Certificate",
        "location": "Universitas Nusa Putra",
        "activity_mode": ActivityMode.OFFLINE,
        "start_date": datetime(2027, 2, 20, 2, 0),
        "end_date": datetime(2027, 2, 20, 5, 0),
        "registration_start": datetime(2027, 2, 1, 1, 0),
        "registration_end": datetime(2027, 2, 19, 16, 59),
        "quota": 100,
        "price": Decimal("0.00"),
        "status": ActivityStatus.DRAFT,
    }

    # TEST 1
    activity = repository.create(data)

    activity_id = activity.id

    assert activity_id is not None

    assert activity.status == ActivityStatus.DRAFT

    success("Create draft activity")

    # TEST 2
    result = repository.get_by_id(activity_id)

    assert result is not None
    assert result.id == activity_id

    success("Get activity by ID")

    # TEST 3
    result = repository.get_by_slug(activity.slug)

    assert result is not None
    assert result.id == activity_id

    success("Get activity by slug")

    # TEST 4
    items, total = repository.get_all(
        ActivityFilter(search=test_keyword)
    )

    assert total == 1
    assert items[0].id == activity_id

    success("Search activity")

    # TEST 5
    items, total = repository.get_all(
        ActivityFilter(
            search=test_keyword,
            category_id=category.id,
        )
    )

    assert total == 1

    success("Filter activity by category")

    # TEST 6
    items, total = repository.get_all(
        ActivityFilter(
            search=test_keyword,
            organization_id=organization.id,
        )
    )

    assert total == 1

    success("Filter activity by organization")

    # TEST 7
    items, total = repository.get_all(
        ActivityFilter(
            search=test_keyword,
            activity_mode=ActivityMode.OFFLINE,
        )
    )

    assert total == 1

    success("Filter activity by mode")

    # TEST 8
    items, total = repository.get_all(
        ActivityFilter(
            search=test_keyword,
            status=ActivityStatus.DRAFT,
        )
    )

    assert total == 1

    success("Filter activity by status")

    # TEST 9
    items, total = repository.get_all(
        ActivityFilter(
            search=test_keyword,
            is_free=True,
        )
    )

    assert total == 1

    success("Filter free activity")

    # TEST 10
    items, total = repository.get_all(
        ActivityFilter(
            search=test_keyword,
            is_free=False,
        )
    )

    assert total == 0

    success("Exclude free activity from paid filter")

    # TEST 11
    items, total = repository.get_all(
        ActivityFilter(
            search=test_keyword,
            start_from="2027-02-01T00:00:00Z",
            start_until="2027-02-28T23:59:59Z",
        )
    )

    assert total == 1

    success("Filter activity by date range")

    # TEST 12
    items, total = repository.get_all(
        ActivityFilter(search=test_keyword),
        offset=1,
        limit=1,
    )

    assert total == 1
    assert items == []

    success("Activity pagination")

    # TEST 13
    items, total = repository.get_public(
        ActivityFilter(search=test_keyword)
    )

    assert total == 0

    success("Draft excluded from public list")

    # TEST 14
    assert repository.get_public_by_id(
        activity_id
    ) is None

    success("Draft excluded from public detail")

    # TEST 15
    assert repository.has_activity_access(
        activity_id,
        organization_user.id,
    )

    success("Active organization member has access")

    # TEST 16
    assert not repository.has_activity_access(
        activity_id,
        student.id,
    )

    success("Student has no management access")

    # TEST 17
    items, total = repository.get_by_user_id(
        user_id=organization_user.id,
        filters=ActivityFilter(search=test_keyword),
    )

    assert total == 1
    assert items[0].id == activity_id

    success("Get own organization activities")

    # TEST 18
    items, total = repository.get_by_user_id(
        user_id=student.id,
        filters=ActivityFilter(search=test_keyword),
    )

    assert total == 0

    success("Student cannot access organization list")

    # TEST 19
    assert repository.get_category_by_id(
        category.id
    ).id == category.id

    success("Get related category")

    # TEST 20
    assert repository.get_organization_by_id(
        organization.id
    ).id == organization.id

    success("Get related organization")

    # TEST 21
    activity = repository.update(
        activity,
        {
            "quota": 150,
            "price": Decimal("25000.00"),
            "updated_by": organization_user.id,
        },
    )

    assert activity.quota == 150
    assert activity.price == Decimal("25000.00")

    success("Update activity")

    # TEST 22
    items, total = repository.get_all(
        ActivityFilter(
            search=test_keyword,
            is_free=False,
        )
    )

    assert total == 1

    success("Filter paid activity")

    # TEST 23
    history = repository.create_status_history(
        activity_id=activity_id,
        changed_by=organization_user.id,
        previous_status=None,
        new_status=ActivityStatus.DRAFT,
        notes="Activity created",
    )

    assert history.id is not None
    assert history.new_status == ActivityStatus.DRAFT

    success("Create initial status history")

    # TEST 24
    activity = repository.update(
        activity,
        {
            "status": ActivityStatus.PENDING,
        },
    )

    repository.create_status_history(
        activity_id=activity_id,
        changed_by=organization_user.id,
        previous_status=ActivityStatus.DRAFT,
        new_status=ActivityStatus.PENDING,
        notes="Submitted for review",
    )

    assert activity.status == ActivityStatus.PENDING

    items, total = repository.get_public(
        ActivityFilter(search=test_keyword)
    )

    assert total == 0

    success("Pending excluded from public list")

    # TEST 25
    activity = repository.update(
        activity,
        {
            "status": ActivityStatus.PUBLISHED,
            "published_at": utc_now(),
            "reviewed_at": utc_now(),
            "reviewed_by": admin.id,
            "updated_by": admin.id,
        },
    )

    repository.create_status_history(
        activity_id=activity_id,
        changed_by=admin.id,
        previous_status=ActivityStatus.PENDING,
        new_status=ActivityStatus.PUBLISHED,
        notes="Approved by administrator",
    )

    items, total = repository.get_public(
        ActivityFilter(search=test_keyword)
    )

    assert total == 1

    success("Published activity visible publicly")

    # TEST 26
    assert repository.get_public_by_id(
        activity_id
    ) is not None

    success("Published activity public detail")

    # TEST 27
    assert repository.get_public_by_slug(
        activity.slug
    ) is not None

    success("Published activity public slug")

    # TEST 28
    items, total = repository.get_public(
        ActivityFilter(
            search=test_keyword,
            status=ActivityStatus.DRAFT,
        )
    )

    assert total == 0

    success("Public filter cannot expose draft")

    # TEST 29
    histories, total = repository.get_status_histories(
        activity_id
    )

    assert total == 3

    assert histories[0].new_status == (
        ActivityStatus.PUBLISHED
    )

    success("Get ordered status histories")

    # TEST 30
    db.refresh(activity)

    internal_response = ActivityResponse.model_validate(
        activity
    )

    public_response = ActivityPublicResponse.model_validate(
        activity
    )

    assert internal_response.id == activity_id

    assert "meeting_url" not in (
        public_response.model_dump()
    )

    success("Activity ORM response validation")

    # TEST 31
    history_response = (
        ActivityStatusHistoryResponse.model_validate(
            histories[0]
        )
    )

    assert history_response.new_status == (
        ActivityStatus.PUBLISHED
    )

    success("Status history ORM response validation")

    # TEST 32
    locked_activity = repository.get_by_id(
        activity_id,
        for_update=True,
    )

    assert locked_activity is not None

    success("Activity row locking query")

    # TEST 33
    member.is_active = False

    db.flush()

    assert not repository.has_activity_access(
        activity_id,
        organization_user.id,
    )

    success("Inactive membership access denied")

    # TEST 34
    items, total = repository.get_by_user_id(
        user_id=organization_user.id,
        filters=ActivityFilter(search=test_keyword),
    )

    assert total == 0

    success("Inactive membership activities excluded")

    member.is_active = True

    db.flush()

    # TEST 35
    activity = repository.soft_delete(
        activity=activity,
        deleted_at=utc_now(),
        updated_by=admin.id,
    )

    assert activity.deleted_at is not None

    success("Soft delete activity")

    # TEST 36
    assert repository.get_by_id(
        activity_id
    ) is None

    success("Deleted activity excluded from default query")

    # TEST 37
    assert repository.get_by_id(
        activity_id,
        include_deleted=True,
    ) is not None

    success("Deleted activity remains in database")

    # TEST 38
    items, total = repository.get_public(
        ActivityFilter(search=test_keyword)
    )

    assert total == 0

    assert repository.get_public_by_id(
        activity_id
    ) is None

    assert repository.get_public_by_slug(
        activity.slug
    ) is None

    success("Deleted activity excluded from public queries")

    # TEST 39
    assert repository.get_by_slug(
        activity.slug
    ) is None

    assert repository.get_by_slug(
        activity.slug,
        include_deleted=True,
    ) is not None

    success("Deleted slug remains reserved")

    # TEST 40
    histories, total = repository.get_status_histories(
        activity_id
    )

    assert total == 3

    success("Status histories preserved after soft delete")

    # TEST 41
    items, total = repository.get_all(
        ActivityFilter(search=test_keyword),
        include_deleted=True,
    )

    assert total == 1

    success("Internal query can include deleted activities")

    # TEST 42
    assert not repository.has_activity_access(
        activity_id,
        organization_user.id,
    )

    success("Deleted activity management access denied")

    assert PASSED == 42

    print()
    print("=" * 50)
    print(f"ALL {PASSED} TESTS PASSED")
    print("=" * 50)


def main():

    original_session = SessionLocal()

    try:
        engine = original_session.get_bind()

        before = get_counts(original_session)

    finally:
        original_session.close()

    print("Before testing:", before)
    print()

    with engine.connect() as connection:

        transaction = connection.begin()

        db = Session(
            bind=connection,
            join_transaction_mode="rollback_only",
        )

        try:
            run_tests(db)

        finally:
            db.close()

            if transaction.is_active:
                transaction.rollback()

            print()
            print("Test transaction rolled back")

    with SessionLocal() as verification_session:

        after = get_counts(
            verification_session
        )

    print("Before testing:", before)
    print("After testing :", after)

    assert before == after, (
        "Database record counts changed after testing"
    )

    print("Database record counts unchanged")


if __name__ == "__main__":
    main()


from datetime import datetime, timedelta, timezone
from decimal import Decimal
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database.session import SessionLocal

from app.models.activity import Activity
from app.models.activity_enums import ActivityStatus
from app.models.activity_status_history import (
    ActivityStatusHistory,
)
from app.models.category import Category
from app.models.organization import Organization
from app.models.organization_member import OrganizationMember
from app.models.user import User, UserRole

from app.schemas.activity import (
    ActivityCreate,
    ActivityUpdate,
    ActivityFilter,
)
from app.schemas.common import PaginationParams

from app.services.activity_service import ActivityService


PASSED = 0


def success(message):

    global PASSED

    PASSED += 1

    print(f"[PASS] {message}")


def expect_http_error(
    expected_status,
    action,
    message,
):

    try:

        action()

    except HTTPException as exc:

        assert exc.status_code == expected_status, (
            f"{message}: expected {expected_status}, "
            f"received {exc.status_code}: {exc.detail}"
        )

        success(message)

    else:

        raise AssertionError(
            f"Expected HTTP {expected_status}: {message}"
        )


def get_counts(db):

    return (
        db.scalar(
            select(func.count(Activity.id))
        ),
        db.scalar(
            select(func.count(ActivityStatusHistory.id))
        ),
    )


def run_tests(db):

    service = ActivityService(db)

    pagination = PaginationParams(
        page=1,
        page_size=10,
    )

    category = db.scalar(
        select(Category)
        .where(Category.is_active.is_(True))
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

    assert category is not None, "Active category required"

    assert admin is not None, "Active admin required"

    assert student is not None, "Active student required"

    assert membership is not None, (
        "Active organization membership required"
    )

    member, organization, organization_user = membership

    suffix = uuid4().hex[:8]

    keyword = f"ServiceTest-{suffix}"

    now = datetime.now(timezone.utc).replace(
        microsecond=0
    )

    start_date = now + timedelta(days=30)

    end_date = start_date + timedelta(hours=3)

    registration_start = now + timedelta(days=1)

    registration_end = start_date - timedelta(days=1)

    data = {
        "category_id": category.id,
        "organization_id": organization.id,
        "title": f"{keyword} AI Workshop",
        "description": (
            "Activity Service testing for NusaActivity"
        ),
        "organizer_name": organization.name,
        "activity_mode": "offline",
        "location": "Universitas Nusa Putra",
        "start_date": start_date,
        "end_date": end_date,
        "registration_start": registration_start,
        "registration_end": registration_end,
        "quota": 100,
        "price": "0.00",
    }

    payload = ActivityCreate.model_validate(
        data
    )

    # TEST 1
    activity = service.create_activity(
        payload,
        organization_user,
    )

    activity_id = activity.id

    assert activity.status == ActivityStatus.DRAFT

    assert activity.created_by == organization_user.id

    success("Organization creates draft activity")

    # TEST 2
    histories = service.get_status_histories(
        activity_id,
        pagination,
        organization_user,
    )

    assert histories.total == 1

    assert histories.items[0].previous_status is None

    assert histories.items[0].new_status == (
        ActivityStatus.DRAFT
    )

    success("Initial status history created")

    # TEST 3
    duplicate = service.create_activity(
        payload,
        organization_user,
    )

    duplicate_id = duplicate.id

    assert duplicate.slug != activity.slug

    success("Duplicate title generates unique slug")

    # TEST 4
    admin_payload = ActivityCreate.model_validate(
        {
            **data,
            "organization_id": None,
            "title": f"{keyword} Admin Activity",
            "organizer_name": "Administrator",
        }
    )

    admin_activity = service.create_activity(
        admin_payload,
        admin,
    )

    admin_activity_id = admin_activity.id

    assert admin_activity.organization_id is None

    assert admin_activity.created_by == admin.id

    success("Admin creates activity without organization")

    # TEST 5
    expect_http_error(
        403,
        lambda: service.create_activity(
            payload,
            student,
        ),
        "Student cannot create activity",
    )

    # TEST 6
    expect_http_error(
        422,
        lambda: service.create_activity(
            admin_payload,
            organization_user,
        ),
        "Organization ID required for organization user",
    )

    # TEST 7
    invalid_category = ActivityCreate.model_validate(
        {
            **data,
            "category_id": 9223372036854775807,
        }
    )

    expect_http_error(
        404,
        lambda: service.create_activity(
            invalid_category,
            admin,
        ),
        "Missing category rejected",
    )

    # TEST 8
    invalid_organization = ActivityCreate.model_validate(
        {
            **data,
            "organization_id": 9223372036854775807,
        }
    )

    expect_http_error(
        404,
        lambda: service.create_activity(
            invalid_organization,
            admin,
        ),
        "Missing organization rejected",
    )

    # TEST 9
    category.is_active = False

    db.flush()

    expect_http_error(
        409,
        lambda: service.create_activity(
            payload,
            admin,
        ),
        "Inactive category rejected",
    )

    category.is_active = True

    db.flush()

    # TEST 10
    organization.is_active = False

    db.flush()

    expect_http_error(
        409,
        lambda: service.create_activity(
            payload,
            admin,
        ),
        "Inactive organization rejected",
    )

    organization.is_active = True

    db.flush()

    # TEST 11
    organization.is_verified = False

    db.flush()

    unverified_activity = service.create_activity(
        ActivityCreate.model_validate(
            {
                **data,
                "title": f"{keyword} Unverified Draft",
            }
        ),
        organization_user,
    )

    assert unverified_activity.status == (
        ActivityStatus.DRAFT
    )

    success("Unverified organization can create draft")

    organization.is_verified = True

    db.flush()

    # TEST 12
    result = service.get_activity(
        activity_id,
        organization_user,
    )

    assert result.id == activity_id

    success("Organization can access own activity")

    # TEST 13
    expect_http_error(
        403,
        lambda: service.get_activity(
            admin_activity_id,
            organization_user,
        ),
        "Organization cannot access admin-only activity",
    )

    # TEST 14
    expect_http_error(
        403,
        lambda: service.get_activity(
            activity_id,
            student,
        ),
        "Student cannot access internal activity",
    )

    # TEST 15
    result = service.get_activity(
        activity_id,
        admin,
    )

    assert result.id == activity_id

    success("Admin can access organization activity")

    # TEST 16
    expect_http_error(
        404,
        lambda: service.get_public_activity(
            activity_id
        ),
        "Draft public detail rejected",
    )

    # TEST 17
    result = service.get_public_activities(
        pagination,
        ActivityFilter(search=keyword),
    )

    assert result.total == 0

    success("Draft excluded from public list")

    # TEST 18
    result = service.get_all_activities(
        pagination,
        ActivityFilter(search=keyword),
        admin,
    )

    assert result.total == 4

    success("Admin can list all test activities")

    # TEST 19
    expect_http_error(
        403,
        lambda: service.get_all_activities(
            pagination,
            ActivityFilter(search=keyword),
            organization_user,
        ),
        "Organization cannot access admin list",
    )

    # TEST 20
    result = service.get_my_activities(
        pagination,
        ActivityFilter(search=keyword),
        organization_user,
    )

    assert result.total == 3

    success("Organization can list own activities")

    # TEST 21
    expect_http_error(
        403,
        lambda: service.get_my_activities(
            pagination,
            ActivityFilter(search=keyword),
            student,
        ),
        "Student cannot access organization list",
    )

    # TEST 22
    member.is_active = False

    db.flush()

    expect_http_error(
        403,
        lambda: service.create_activity(
            payload,
            organization_user,
        ),
        "Inactive membership cannot create activity",
    )

    # TEST 23
    expect_http_error(
        403,
        lambda: service.get_activity(
            activity_id,
            organization_user,
        ),
        "Inactive membership cannot access activity",
    )

    member.is_active = True

    db.flush()

    # TEST 24
    original_slug = activity.slug

    updated = service.update_activity(
        activity_id,
        ActivityUpdate(
            title=f"{keyword} Updated Workshop",
            quota=150,
            price=Decimal("25000.00"),
        ),
        organization_user,
    )

    assert updated.quota == 150

    assert updated.price == Decimal("25000.00")

    assert updated.updated_by == organization_user.id

    assert updated.slug == original_slug

    success("Valid partial update preserves slug")

    # TEST 25
    expect_http_error(
        422,
        lambda: service.update_activity(
            activity_id,
            ActivityUpdate(
                end_date=start_date - timedelta(hours=1)
            ),
            organization_user,
        ),
        "Merged activity dates validated",
    )

    # TEST 26
    expect_http_error(
        422,
        lambda: service.update_activity(
            activity_id,
            ActivityUpdate(
                registration_end=(
                    start_date + timedelta(hours=1)
                )
            ),
            organization_user,
        ),
        "Merged registration dates validated",
    )

    # TEST 27
    expect_http_error(
        422,
        lambda: service.update_activity(
            activity_id,
            ActivityUpdate(location=None),
            organization_user,
        ),
        "Offline location cannot be removed",
    )

    # TEST 28
    updated = service.update_activity(
        activity_id,
        ActivityUpdate(quota=None),
        organization_user,
    )

    assert updated.quota is None

    success("Quota can be changed to unlimited")

    # TEST 29
    updated = service.update_activity(
        activity_id,
        ActivityUpdate(
            organizer_name="Unauthorized organizer name"
        ),
        organization_user,
    )

    assert updated.organizer_name == organization.name

    success("Organizer name derived from organization")

    # TEST 30
    expect_http_error(
        403,
        lambda: service.update_activity(
            admin_activity_id,
            ActivityUpdate(quota=50),
            organization_user,
        ),
        "Organization cannot update unrelated activity",
    )

    # TEST 31
    expect_http_error(
        403,
        lambda: service.update_activity(
            activity_id,
            ActivityUpdate(quota=50),
            student,
        ),
        "Student cannot update activity",
    )

    # TEST 32
    activity = service.repository.get_by_id(
        activity_id
    )

    service.repository.update(
        activity,
        {"status": ActivityStatus.PENDING},
    )

    db.commit()

    expect_http_error(
        409,
        lambda: service.update_activity(
            activity_id,
            ActivityUpdate(quota=200),
            admin,
        ),
        "Pending activity cannot be updated",
    )

    # TEST 33
    expect_http_error(
        409,
        lambda: service.delete_activity(
            activity_id,
            admin,
        ),
        "Pending activity cannot be deleted",
    )

    # TEST 34
    expect_http_error(
        403,
        lambda: service.delete_activity(
            admin_activity_id,
            organization_user,
        ),
        "Organization cannot delete unrelated activity",
    )

    # TEST 35
    expect_http_error(
        403,
        lambda: service.delete_activity(
            duplicate_id,
            student,
        ),
        "Student cannot delete activity",
    )

    # TEST 36
    response = service.delete_activity(
        duplicate_id,
        organization_user,
    )

    assert response.message == (
        "Activity deleted successfully"
    )

    success("Organization can soft delete own draft")

    # TEST 37
    expect_http_error(
        404,
        lambda: service.get_activity(
            duplicate_id,
            admin,
        ),
        "Deleted activity excluded from default detail",
    )

    # TEST 38
    deleted = service.get_activity(
        duplicate_id,
        admin,
        include_deleted=True,
    )

    assert deleted.deleted_at is not None

    success("Admin can access deleted activity")

    # TEST 39
    expect_http_error(
        403,
        lambda: service.get_activity(
            duplicate_id,
            organization_user,
            include_deleted=True,
        ),
        "Organization cannot access deleted activity",
    )

    # TEST 40
    histories = service.get_status_histories(
        duplicate_id,
        pagination,
        admin,
        include_deleted=True,
    )

    assert histories.total == 1

    success("Deleted activity status history preserved")

    # TEST 41
    expect_http_error(
        403,
        lambda: service.get_status_histories(
            admin_activity_id,
            pagination,
            organization_user,
        ),
        "Unrelated activity history access denied",
    )

    # TEST 42
    result = service.get_all_activities(
        pagination,
        ActivityFilter(search=keyword),
        admin,
        include_deleted=True,
    )

    assert result.total == 4

    success("Admin list includes deleted activities")

    # TEST 43
    result = service.get_all_activities(
        pagination,
        ActivityFilter(search=keyword),
        admin,
    )

    assert result.total == 3

    success("Default admin list excludes deleted activities")

    # TEST 44
    expect_http_error(
        404,
        lambda: service.get_public_activity_by_slug(
            original_slug
        ),
        "Unpublished slug cannot be accessed publicly",
    )

    assert PASSED == 44

    print()
    print("=" * 50)
    print(f"ALL {PASSED} TESTS PASSED")
    print("=" * 50)


def main():

    with SessionLocal() as original_session:

        engine = original_session.get_bind()

        before = get_counts(
            original_session
        )

    print("Before testing:", before)
    print()

    with engine.connect() as connection:

        transaction = connection.begin()

        db = Session(
            bind=connection,
            join_transaction_mode="create_savepoint",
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

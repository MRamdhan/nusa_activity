
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database.session import SessionLocal

from app.models.activity import Activity
from app.models.activity_enums import ActivityStatus
from app.models.activity_status_history import ActivityStatusHistory
from app.models.category import Category
from app.models.organization import Organization
from app.models.organization_member import OrganizationMember
from app.models.user import User, UserRole

from app.schemas.activity import (
    ActivityCreate,
    ActivityUpdate,
    ActivityFilter,
    ActivityWorkflowAction,
    ActivityReject,
)
from app.schemas.common import PaginationParams

from app.services.activity_publication_service import (
    ActivityPublicationService,
)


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

    service = ActivityPublicationService(db)

    pagination = PaginationParams()

    action = ActivityWorkflowAction()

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

    assert category is not None
    assert admin is not None
    assert student is not None
    assert membership is not None

    member, organization, organization_user = membership

    keyword = f"PublicationTest-{uuid4().hex[:8]}"

    now = datetime.now(timezone.utc).replace(
        microsecond=0
    )

    data = {
        "category_id": category.id,
        "organization_id": organization.id,
        "title": f"{keyword} Workshop",
        "description": (
            "Publication workflow testing for NusaActivity"
        ),
        "organizer_name": organization.name,
        "activity_mode": "offline",
        "location": "Universitas Nusa Putra",
        "start_date": now + timedelta(days=30),
        "end_date": now + timedelta(days=30, hours=3),
        "registration_start": now,
        "registration_end": now + timedelta(days=29),
        "quota": 100,
        "price": "0.00",
    }

    activity = service.create_activity(
        ActivityCreate.model_validate(data),
        organization_user,
    )

    activity_id = activity.id

    # TEST 1

    assert activity.status == ActivityStatus.DRAFT

    success("Initial activity status is draft")

    # TEST 2

    expect_http_error(
        403,
        lambda: service.submit_activity(
            activity_id, action, student
        ),
        "Student cannot submit activity",
    )

    # TEST 3

    expect_http_error(
        403,
        lambda: service.submit_activity(
            activity_id, action, admin
        ),
        "Admin cannot use organization submit action",
    )

    # TEST 4

    expect_http_error(
        403,
        lambda: service.publish_activity(
            activity_id, action, organization_user
        ),
        "Organization cannot publish directly",
    )

    # TEST 5

    organization.is_verified = False

    db.commit()

    expect_http_error(
        409,
        lambda: service.submit_activity(
            activity_id, action, organization_user
        ),
        "Unverified organization cannot submit",
    )

    organization.is_verified = True

    db.commit()

    # TEST 6

    member.is_active = False

    db.commit()

    expect_http_error(
        403,
        lambda: service.submit_activity(
            activity_id, action, organization_user
        ),
        "Inactive membership cannot submit",
    )

    member.is_active = True

    db.commit()

    # TEST 7

    organization.is_active = False

    db.commit()

    expect_http_error(
        403,
        lambda: service.submit_activity(
            activity_id, action, organization_user
        ),
        "Inactive organization cannot submit",
    )

    organization.is_active = True

    db.commit()

    # TEST 8

    category.is_active = False

    db.commit()

    expect_http_error(
        409,
        lambda: service.submit_activity(
            activity_id, action, organization_user
        ),
        "Inactive category prevents submission",
    )

    category.is_active = True

    db.commit()

    # TEST 9

    expect_http_error(
        409,
        lambda: service.approve_activity(
            activity_id, action, admin
        ),
        "Draft cannot be approved",
    )

    # TEST 10

    activity = service.submit_activity(
        activity_id, action, organization_user
    )

    assert activity.status == ActivityStatus.PENDING

    success("Organization submits draft successfully")

    # TEST 11

    expect_http_error(
        409,
        lambda: service.submit_activity(
            activity_id, action, organization_user
        ),
        "Duplicate submission rejected",
    )

    # TEST 12

    expect_http_error(
        404,
        lambda: service.get_public_activity(activity_id),
        "Pending activity hidden publicly",
    )

    # TEST 13

    expect_http_error(
        403,
        lambda: service.approve_activity(
            activity_id, action, organization_user
        ),
        "Organization cannot approve activity",
    )

    # TEST 14

    expect_http_error(
        403,
        lambda: service.reject_activity(
            activity_id,
            ActivityReject(
                rejection_reason="Testing rejection"
            ),
            organization_user,
        ),
        "Organization cannot reject activity",
    )

    # TEST 15

    rejection_reason = "Please improve the activity description"

    activity = service.reject_activity(
        activity_id,
        ActivityReject(
            rejection_reason=rejection_reason
        ),
        admin,
    )

    assert activity.status == ActivityStatus.REJECTED

    assert activity.rejection_reason == rejection_reason

    success("Admin rejects pending activity")

    # TEST 16

    assert activity.reviewed_by == admin.id

    assert activity.reviewed_at is not None

    assert activity.published_at is None

    success("Rejection metadata recorded")

    # TEST 17

    expect_http_error(
        404,
        lambda: service.get_public_activity(activity_id),
        "Rejected activity hidden publicly",
    )

    # TEST 18

    expect_http_error(
        409,
        lambda: service.submit_activity(
            activity_id, action, organization_user
        ),
        "Rejected activity must be revised first",
    )

    # TEST 19

    expect_http_error(
        409,
        lambda: service.update_activity(
            activity_id,
            ActivityUpdate(quota=200),
            organization_user,
        ),
        "Rejected activity cannot be updated directly",
    )

    # TEST 20

    activity = service.revise_activity(
        activity_id, action, organization_user
    )

    assert activity.status == ActivityStatus.DRAFT

    assert activity.rejection_reason is None

    assert activity.reviewed_by is None

    assert activity.reviewed_at is None

    success("Rejected activity returned to draft")

    # TEST 21

    activity = service.update_activity(
        activity_id,
        ActivityUpdate(
            description=(
                "Improved workshop description after revision"
            ),
            quota=150,
        ),
        organization_user,
    )

    assert activity.quota == 150

    success("Revised draft can be updated")

    # TEST 22

    activity = service.submit_activity(
        activity_id, action, organization_user
    )

    assert activity.status == ActivityStatus.PENDING

    success("Revised activity resubmitted")

    # TEST 23

    organization.is_verified = False

    db.commit()

    expect_http_error(
        409,
        lambda: service.approve_activity(
            activity_id, action, admin
        ),
        "Approval requires verified organization",
    )

    organization.is_verified = True

    db.commit()

    # TEST 24

    activity = service.approve_activity(
        activity_id, action, admin
    )

    assert activity.status == ActivityStatus.PUBLISHED

    success("Admin approves pending activity")

    # TEST 25

    assert activity.published_at is not None

    assert activity.reviewed_at is not None

    assert activity.reviewed_by == admin.id

    assert activity.rejection_reason is None

    success("Publication metadata recorded")

    # TEST 26

    result = service.get_public_activity(activity_id)

    assert result.id == activity_id

    success("Published activity visible publicly")

    # TEST 27

    result = service.get_public_activities(
        pagination,
        ActivityFilter(search=keyword),
    )

    assert result.total == 1

    success("Published activity included in public list")

    # TEST 28

    expect_http_error(
        409,
        lambda: service.approve_activity(
            activity_id, action, admin
        ),
        "Duplicate approval rejected",
    )

    # TEST 29

    expect_http_error(
        409,
        lambda: service.update_activity(
            activity_id,
            ActivityUpdate(quota=200),
            admin,
        ),
        "Published activity cannot be updated",
    )

    # TEST 30

    expect_http_error(
        409,
        lambda: service.delete_activity(
            activity_id, admin
        ),
        "Published activity cannot be deleted",
    )

    # TEST 31

    expect_http_error(
        409,
        lambda: service.complete_activity(
            activity_id, action, admin
        ),
        "Activity cannot complete before end date",
    )

    # TEST 32

    expect_http_error(
        403,
        lambda: service.cancel_activity(
            activity_id,
            ActivityWorkflowAction(
                notes="Testing cancellation"
            ),
            organization_user,
        ),
        "Organization cannot cancel activity",
    )

    # TEST 33

    expect_http_error(
        422,
        lambda: service.cancel_activity(
            activity_id, action, admin
        ),
        "Cancellation reason required",
    )

    # TEST 34

    histories = service.get_status_histories(
        activity_id,
        pagination,
        admin,
    )

    assert histories.total == 6

    expected_statuses = [
        ActivityStatus.PUBLISHED,
        ActivityStatus.PENDING,
        ActivityStatus.DRAFT,
        ActivityStatus.REJECTED,
        ActivityStatus.PENDING,
        ActivityStatus.DRAFT,
    ]

    assert [
        item.new_status
        for item in histories.items
    ] == expected_statuses

    success("Status history sequence is correct")

    # TEST 35

    assert any(
        item.notes == rejection_reason
        for item in histories.items
    )

    success("Rejection reason preserved in history")

    # TEST 36

    activity = service.cancel_activity(
        activity_id,
        ActivityWorkflowAction(
            notes="Activity cancelled due to scheduling conflict"
        ),
        admin,
    )

    assert activity.status == ActivityStatus.CANCELLED

    success("Admin cancels published activity")

    # TEST 37

    expect_http_error(
        404,
        lambda: service.get_public_activity(activity_id),
        "Cancelled activity hidden publicly",
    )

    # TEST 38

    expect_http_error(
        409,
        lambda: service.publish_activity(
            activity_id, action, admin
        ),
        "Cancelled activity cannot be republished",
    )

    # TEST 39

    admin_activity = service.create_activity(
        ActivityCreate.model_validate(
            {
                **data,
                "organization_id": None,
                "title": f"{keyword} Admin Event",
                "organizer_name": "Universitas Nusa Putra",
            }
        ),
        admin,
    )

    admin_activity_id = admin_activity.id

    admin_activity = service.publish_activity(
        admin_activity_id, action, admin
    )

    assert admin_activity.status == ActivityStatus.PUBLISHED

    assert admin_activity.organization_id is None

    success("Admin directly publishes without organization")

    # TEST 40

    histories = service.get_status_histories(
        admin_activity_id,
        pagination,
        admin,
    )

    assert histories.total == 2

    assert histories.items[0].previous_status == (
        ActivityStatus.DRAFT
    )

    assert histories.items[0].new_status == (
        ActivityStatus.PUBLISHED
    )

    success("Direct publication history recorded")

    # TEST 41

    # Simulate elapsed event time inside test transaction.

    past = now.replace(tzinfo=None)

    service.repository.update(
        admin_activity,
        {
            "registration_start": past - timedelta(days=10),
            "registration_end": past - timedelta(days=3),
            "start_date": past - timedelta(days=2),
            "end_date": past - timedelta(days=1),
        },
    )

    db.commit()

    admin_activity = service.complete_activity(
        admin_activity_id, action, admin
    )

    assert admin_activity.status == ActivityStatus.COMPLETED

    success("Admin completes ended activity")

    # TEST 42

    expect_http_error(
        404,
        lambda: service.get_public_activity(
            admin_activity_id
        ),
        "Completed activity excluded from public detail",
    )

    # TEST 43

    online_activity = service.create_activity(
        ActivityCreate.model_validate(
            {
                **data,
                "title": f"{keyword} Online Event",
                "activity_mode": "online",
                "location": None,
                "meeting_url": None,
            }
        ),
        organization_user,
    )

    expect_http_error(
        422,
        lambda: service.submit_activity(
            online_activity.id,
            action,
            organization_user,
        ),
        "Online activity requires meeting URL before submission",
    )

    # TEST 44

    expired_activity = service.create_activity(
        ActivityCreate.model_validate(
            {
                **data,
                "title": f"{keyword} Expired Registration",
                "registration_start": now - timedelta(days=5),
                "registration_end": now - timedelta(days=1),
            }
        ),
        organization_user,
    )

    expect_http_error(
        409,
        lambda: service.submit_activity(
            expired_activity.id,
            action,
            organization_user,
        ),
        "Expired registration prevents submission",
    )

    # TEST 45

    deleted_activity = service.create_activity(
        ActivityCreate.model_validate(
            {
                **data,
                "title": f"{keyword} Deleted Draft",
            }
        ),
        organization_user,
    )

    deleted_id = deleted_activity.id

    service.delete_activity(
        deleted_id,
        organization_user,
    )

    expect_http_error(
        404,
        lambda: service.submit_activity(
            deleted_id, action, organization_user
        ),
        "Deleted activity cannot be submitted",
    )

    # TEST 46

    result = service.get_public_activities(
        pagination,
        ActivityFilter(search=keyword),
    )

    assert result.total == 0

    success("No invalid test activities visible publicly")

    assert PASSED == 46

    print()
    print("=" * 50)
    print(f"ALL {PASSED} TESTS PASSED")
    print("=" * 50)


def main():

    with SessionLocal() as original_session:

        engine = original_session.get_bind()

        before = get_counts(original_session)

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

        after = get_counts(verification_session)

    print("Before testing:", before)
    print("After testing :", after)

    assert before == after, (
        "Database record counts changed after testing"
    )

    print("Database record counts unchanged")


if __name__ == "__main__":
    main()

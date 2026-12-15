
from datetime import datetime
from decimal import Decimal

from pydantic import ValidationError

from app.models.activity_enums import (
    ActivityMode,
    ActivityStatus,
)

from app.schemas.activity import (
    ActivityCreate,
    ActivityUpdate,
    ActivityFilter,
    ActivityReject,
    ActivityWorkflowAction,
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


def expect_validation_error(
    schema,
    data,
    message,
):
    try:
        schema.model_validate(data)

    except ValidationError:
        success(message)

    else:
        raise AssertionError(
            f"Validation should fail: {message}"
        )


def main():

    valid_data = {
        "category_id": 1,
        "organization_id": 1,
        "title": "Seminar Artificial Intelligence",
        "description": (
            "Seminar pengenalan Artificial Intelligence "
            "untuk mahasiswa Universitas Nusa Putra."
        ),
        "organizer_name": "HMTI",
        "requirements": "Mahasiswa aktif",
        "benefits": "Sertifikat dan pengetahuan AI",
        "poster_url": None,
        "location": "Universitas Nusa Putra",
        "meeting_url": None,
        "activity_mode": "offline",
        "start_date": "2027-01-20T09:00:00+07:00",
        "end_date": "2027-01-20T12:00:00+07:00",
        "registration_start": "2027-01-01T08:00:00+07:00",
        "registration_end": "2027-01-19T23:59:00+07:00",
        "quota": 100,
        "price": "0.00",
        "contact_person": "Panitia HMTI",
        "contact_phone": "081234567890",
    }

    # TEST 1
    activity = ActivityCreate.model_validate(
        valid_data
    )

    assert activity.title == (
        "Seminar Artificial Intelligence"
    )

    assert activity.activity_mode == ActivityMode.OFFLINE

    success("Valid activity creation")

    # TEST 2
    assert activity.start_date == datetime(
        2027, 1, 20, 2, 0, 0
    )

    assert activity.start_date.tzinfo is None

    success("WIB converted to UTC")

    # TEST 3
    assert activity.price == Decimal("0.00")

    success("Decimal price validation")

    # TEST 4
    admin_data = {
        **valid_data,
        "organization_id": None,
    }

    admin_activity = ActivityCreate.model_validate(
        admin_data
    )

    assert admin_activity.organization_id is None

    success("Activity without organization")

    # TEST 5
    expect_validation_error(
        ActivityCreate,
        {**valid_data, "category_id": 0},
        "Invalid category ID rejected",
    )

    # TEST 6
    expect_validation_error(
        ActivityCreate,
        {**valid_data, "organization_id": -1},
        "Invalid organization ID rejected",
    )

    # TEST 7
    expect_validation_error(
        ActivityCreate,
        {**valid_data, "title": "AI"},
        "Short title rejected",
    )

    # TEST 8
    expect_validation_error(
        ActivityCreate,
        {
            **valid_data,
            "end_date": "2027-01-20T08:00:00+07:00",
        },
        "Invalid activity date range rejected",
    )

    # TEST 9
    expect_validation_error(
        ActivityCreate,
        {
            **valid_data,
            "registration_end": (
                "2026-12-31T08:00:00+07:00"
            ),
        },
        "Invalid registration date range rejected",
    )

    # TEST 10
    expect_validation_error(
        ActivityCreate,
        {
            **valid_data,
            "registration_end": (
                "2027-01-21T08:00:00+07:00"
            ),
        },
        "Registration after activity start rejected",
    )

    # TEST 11
    expect_validation_error(
        ActivityCreate,
        {**valid_data, "quota": 0},
        "Zero quota rejected",
    )

    # TEST 12
    expect_validation_error(
        ActivityCreate,
        {**valid_data, "price": "-1000.00"},
        "Negative price rejected",
    )

    # TEST 13
    expect_validation_error(
        ActivityCreate,
        {**valid_data, "price": "1000.123"},
        "Invalid decimal precision rejected",
    )

    # TEST 14
    expect_validation_error(
        ActivityCreate,
        {**valid_data, "activity_mode": "invalid"},
        "Invalid activity mode rejected",
    )

    # TEST 15
    expect_validation_error(
        ActivityCreate,
        {**valid_data, "location": None},
        "Offline activity without location rejected",
    )

    # TEST 16
    expect_validation_error(
        ActivityCreate,
        {
            **valid_data,
            "activity_mode": "hybrid",
            "location": None,
        },
        "Hybrid activity without location rejected",
    )

    # TEST 17
    online_activity = ActivityCreate.model_validate(
        {
            **valid_data,
            "activity_mode": "online",
            "location": None,
        }
    )

    assert online_activity.activity_mode == ActivityMode.ONLINE

    success("Valid online activity")

    # TEST 18
    expect_validation_error(
        ActivityCreate,
        {
            **valid_data,
            "start_date": "2027-01-20T09:00:00",
        },
        "Datetime without timezone rejected",
    )

    # TEST 19
    expect_validation_error(
        ActivityCreate,
        {**valid_data, "status": "published"},
        "Status injection rejected",
    )

    # TEST 20
    expect_validation_error(
        ActivityCreate,
        {**valid_data, "created_by": 999},
        "Created by injection rejected",
    )

    # TEST 21
    update = ActivityUpdate.model_validate(
        {
            "title": "Seminar AI Updated",
            "quota": 150,
        }
    )

    assert update.model_dump(
        exclude_unset=True
    ) == {
        "title": "Seminar AI Updated",
        "quota": 150,
    }

    success("Valid partial update")

    # TEST 22
    expect_validation_error(
        ActivityUpdate,
        {"title": None},
        "Null required field rejected",
    )

    # TEST 23
    expect_validation_error(
        ActivityUpdate,
        {"start_date": None},
        "Null datetime rejected",
    )

    # TEST 24
    expect_validation_error(
        ActivityUpdate,
        {"organization_id": 999},
        "Organization ownership injection rejected",
    )

    # TEST 25
    expect_validation_error(
        ActivityUpdate,
        {"status": "published"},
        "Status update injection rejected",
    )

    # TEST 26
    update = ActivityUpdate.model_validate(
        {"quota": None}
    )

    assert update.model_dump(
        exclude_unset=True
    ) == {"quota": None}

    success("Unlimited quota accepted")

    # TEST 27
    filters = ActivityFilter.model_validate(
        {
            "search": "Artificial Intelligence",
            "activity_mode": "offline",
            "status": "published",
            "is_free": True,
        }
    )

    assert filters.status == ActivityStatus.PUBLISHED

    assert filters.is_free is True

    success("Valid activity filters")

    # TEST 28
    expect_validation_error(
        ActivityFilter,
        {
            "start_from": "2027-02-01T00:00:00+07:00",
            "start_until": "2027-01-01T00:00:00+07:00",
        },
        "Invalid filter date range rejected",
    )

    # TEST 29
    rejection = ActivityReject.model_validate(
        {
            "rejection_reason": (
                "Informasi kegiatan belum lengkap"
            ),
        }
    )

    assert rejection.rejection_reason

    success("Valid rejection reason")

    # TEST 30
    expect_validation_error(
        ActivityReject,
        {"rejection_reason": "   "},
        "Empty rejection reason rejected",
    )

    # TEST 31
    action = ActivityWorkflowAction.model_validate(
        {"notes": "Activity approved"}
    )

    assert action.notes == "Activity approved"

    success("Valid workflow notes")

    # TEST 32
    assert "meeting_url" not in (
        ActivityPublicResponse.model_fields
    )

    assert "rejection_reason" not in (
        ActivityPublicResponse.model_fields
    )

    assert "created_by" not in (
        ActivityPublicResponse.model_fields
    )

    success("Public response excludes internal fields")

    # TEST 33
    assert "meeting_url" in (
        ActivityResponse.model_fields
    )

    assert "reviewed_by" in (
        ActivityResponse.model_fields
    )

    success("Internal response includes management fields")

    # TEST 34
    history = ActivityStatusHistoryResponse.model_validate(
        {
            "id": 1,
            "activity_id": 1,
            "changed_by": 5,
            "previous_status": "pending",
            "new_status": "published",
            "notes": "Approved by administrator",
            "created_at": datetime(
                2027, 1, 1, 8, 0, 0
            ),
        }
    )

    assert history.previous_status == ActivityStatus.PENDING

    assert history.new_status == ActivityStatus.PUBLISHED

    success("Valid activity status history")

    print()
    print("=" * 50)
    print(f"ALL {PASSED} TESTS PASSED")
    print("=" * 50)


if __name__ == "__main__":
    main()

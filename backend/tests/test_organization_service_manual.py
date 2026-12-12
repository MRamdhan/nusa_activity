from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.session import SessionLocal
from app.models.user import User, UserRole

from app.repositories.organization_repository import (
    OrganizationRepository,
)

from app.services.organization_service import (
    OrganizationService,
)

from app.schemas.common import PaginationParams

from app.schemas.organization import (
    OrganizationCreate,
    OrganizationUpdate,
    OrganizationVerification,
    OrganizationMemberCreate,
    OrganizationMemberUpdate,
    OrganizationResponse,
    OrganizationMemberResponse,
)


def expect_error(action, expected_status):

    try:
        action()

    except HTTPException as exc:

        assert exc.status_code == expected_status, (
            f"Expected {expected_status}, "
            f"received {exc.status_code}"
        )

        print(f"PASS: HTTP {expected_status}")

    else:
        raise AssertionError(
            f"Expected HTTP {expected_status}"
        )


def run_tests(db: Session):

    service = OrganizationService(db)
    repository = OrganizationRepository(db)

    organization_user = db.scalar(
        select(User)
        .where(
            User.role == UserRole.ORGANIZATION,
            User.is_active.is_(True),
        )
        .limit(1)
    )

    student_user = db.scalar(
        select(User)
        .where(
            User.role == UserRole.STUDENT,
            User.is_active.is_(True),
        )
        .limit(1)
    )

    assert organization_user is not None
    assert student_user is not None

    suffix = uuid4().hex[:8]

    payload = OrganizationCreate(
        name=f"Testing Organization {suffix}",
        abbreviation="TEST",
        organization_type="Himpunan Mahasiswa",
        description="Organization service testing",
    )

    # TEST 1: CREATE

    organization = service.create_organization(
        payload
    )

    organization_id = organization.id
    user_id = organization_user.id

    assert organization.is_active is True
    assert organization.is_verified is False

    OrganizationResponse.model_validate(
        organization
    )

    print("PASS: Create organization")

    # TEST 2: DUPLICATE

    expect_error(
        lambda: service.create_organization(payload),
        409,
    )

    # TEST 3: UNVERIFIED ORGANIZATION

    expect_error(
        lambda: service.get_organization(
            organization_id
        ),
        404,
    )

    # TEST 4: UPDATE

    organization = service.update_organization(
        organization_id,
        OrganizationUpdate(
            name=f"Testing Updated {suffix}"
        ),
    )

    assert organization.slug == (
        f"testing-updated-{suffix}"
    )

    print("PASS: Update organization")

    # TEST 5: VERIFY

    organization = service.verify_organization(
        organization_id,
        OrganizationVerification(
            is_verified=True
        ),
    )

    assert organization.is_verified is True

    print("PASS: Verify organization")

    # TEST 6: PUBLIC DETAIL

    assert service.get_organization(
        organization_id
    ).id == organization_id

    print("PASS: Public organization detail")

    # TEST 7: INVALID MEMBER ROLE

    expect_error(
        lambda: service.add_member(
            organization_id,
            OrganizationMemberCreate(
                user_id=student_user.id
            ),
        ),
        422,
    )

    # TEST 8: ADD MEMBER

    member = service.add_member(
        organization_id,
        OrganizationMemberCreate(
            user_id=user_id,
            position="chairperson",
        ),
    )

    assert member.is_active is True

    OrganizationMemberResponse.model_validate(
        member
    )

    print("PASS: Add organization member")

    # TEST 9: DUPLICATE MEMBER

    expect_error(
        lambda: service.add_member(
            organization_id,
            OrganizationMemberCreate(
                user_id=user_id
            ),
        ),
        409,
    )

    # TEST 10: ACTIVE MEMBERSHIP

    assert repository.has_active_membership(
        organization_id,
        user_id,
    )

    print("PASS: Active membership")

    # TEST 11: MEMBER LIST

    result = service.get_members(
        organization_id,
        PaginationParams(),
    )

    assert result.total == 1

    print("PASS: Member pagination")

    # TEST 12: MY ORGANIZATIONS

    result = service.get_my_organizations(
        user_id,
        PaginationParams(
            page=1,
            page_size=100,
        ),
    )

    assert any(
        item.id == organization_id
        for item in result.items
    )

    print("PASS: My organizations")

    # TEST 13: UPDATE MEMBER

    member = service.update_member(
        organization_id,
        user_id,
        OrganizationMemberUpdate(
            position="event_coordinator"
        ),
    )

    assert member.position == "event_coordinator"

    print("PASS: Update member")

    # TEST 14: DEACTIVATE MEMBER

    service.deactivate_member(
        organization_id,
        user_id,
    )

    assert not repository.has_active_membership(
        organization_id,
        user_id,
    )

    print("PASS: Deactivate member")

    # TEST 15: REACTIVATE MEMBER

    service.update_member(
        organization_id,
        user_id,
        OrganizationMemberUpdate(
            is_active=True
        ),
    )

    assert repository.has_active_membership(
        organization_id,
        user_id,
    )

    print("PASS: Reactivate member")

    # TEST 16: DEACTIVATE ORGANIZATION

    service.deactivate_organization(
        organization_id
    )

    assert not repository.has_active_membership(
        organization_id,
        user_id,
    )

    print("PASS: Deactivate organization")

    # TEST 17: HIDDEN ORGANIZATION

    expect_error(
        lambda: service.get_organization(
            organization_id
        ),
        404,
    )

    # TEST 18: VERIFY INACTIVE ORGANIZATION

    expect_error(
        lambda: service.verify_organization(
            organization_id,
            OrganizationVerification(
                is_verified=True
            ),
        ),
        409,
    )

    # TEST 19: REACTIVATE ORGANIZATION

    organization = service.update_organization(
        organization_id,
        OrganizationUpdate(
            is_active=True
        ),
    )

    assert organization.is_active is True

    print("PASS: Reactivate organization")

    print("\nALL 19 TESTS PASSED")


def main():

    original_session = SessionLocal()

    try:
        engine = original_session.get_bind()
    finally:
        original_session.close()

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

            print("Test transaction rolled back")


if __name__ == "__main__":
    main()
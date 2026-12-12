from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.organization import Organization
from app.models.organization_member import OrganizationMember
from app.models.user import User, UserRole


class OrganizationRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(
        self,
        organization_id: int,
    ) -> Organization | None:

        return self.db.scalar(
            select(Organization).where(
                Organization.id == organization_id
            )
        )

    def get_by_name(
        self,
        name: str,
    ) -> Organization | None:

        return self.db.scalar(
            select(Organization).where(
                Organization.name == name
            )
        )

    def get_by_slug(
        self,
        slug: str,
    ) -> Organization | None:

        return self.db.scalar(
            select(Organization).where(
                Organization.slug == slug
            )
        )

    def get_all(
        self,
        offset: int = 0,
        limit: int = 10,
        search: str | None = None,
        is_active: bool | None = True,
        is_verified: bool | None = True,
        organization_type: str | None = None,
    ) -> tuple[list[Organization], int]:

        filters = []

        if is_active is not None:
            filters.append(
                Organization.is_active == is_active
            )

        if is_verified is not None:
            filters.append(
                Organization.is_verified == is_verified
            )

        if organization_type:
            filters.append(
                Organization.organization_type
                == organization_type.strip()
            )

        if search and search.strip():

            keyword = search.strip()

            filters.append(
                or_(
                    Organization.name.contains(
                        keyword,
                        autoescape=True,
                    ),
                    Organization.abbreviation.contains(
                        keyword,
                        autoescape=True,
                    ),
                    Organization.description.contains(
                        keyword,
                        autoescape=True,
                    ),
                    Organization.organization_type.contains(
                        keyword,
                        autoescape=True,
                    ),
                )
            )

        total = self.db.scalar(
            select(func.count(Organization.id))
            .where(*filters)
        ) or 0

        statement = (
            select(Organization)
            .where(*filters)
            .order_by(
                Organization.name.asc(),
                Organization.id.asc(),
            )
            .offset(offset)
            .limit(limit)
        )

        organizations = list(
            self.db.scalars(statement).all()
        )

        return organizations, total

    def get_by_user_id(
        self,
        user_id: int,
        offset: int = 0,
        limit: int = 10,
    ) -> tuple[list[Organization], int]:

        filters = [
            OrganizationMember.user_id == user_id,
            OrganizationMember.is_active.is_(True),
            Organization.is_active.is_(True),
            User.is_active.is_(True),
            User.role == UserRole.ORGANIZATION,
        ]

        total = self.db.scalar(
            select(func.count(Organization.id))
            .select_from(Organization)
            .join(
                OrganizationMember,
                OrganizationMember.organization_id
                == Organization.id,
            )
            .join(
                User,
                User.id == OrganizationMember.user_id,
            )
            .where(*filters)
        ) or 0

        statement = (
            select(Organization)
            .join(
                OrganizationMember,
                OrganizationMember.organization_id
                == Organization.id,
            )
            .join(
                User,
                User.id == OrganizationMember.user_id,
            )
            .where(*filters)
            .order_by(
                Organization.name.asc(),
                Organization.id.asc(),
            )
            .offset(offset)
            .limit(limit)
        )

        return list(
            self.db.scalars(statement).all()
        ), total

    def create(
        self,
        data: dict,
    ) -> Organization:

        organization = Organization(**data)

        self.db.add(organization)
        self.db.flush()

        return organization

    def update(
        self,
        organization: Organization,
        data: dict,
    ) -> Organization:

        for field, value in data.items():
            setattr(organization, field, value)

        self.db.flush()

        return organization

    def get_user_by_id(
        self,
        user_id: int,
    ) -> User | None:

        return self.db.scalar(
            select(User).where(
                User.id == user_id
            )
        )

    def get_member(
        self,
        organization_id: int,
        user_id: int,
    ) -> OrganizationMember | None:

        return self.db.scalar(
            select(OrganizationMember).where(
                OrganizationMember.organization_id
                == organization_id,
                OrganizationMember.user_id == user_id,
            )
        )

    def get_members(
        self,
        organization_id: int,
        offset: int = 0,
        limit: int = 10,
        is_active: bool | None = None,
    ) -> tuple[list[OrganizationMember], int]:

        filters = [
            OrganizationMember.organization_id
            == organization_id
        ]

        if is_active is not None:
            filters.append(
                OrganizationMember.is_active == is_active
            )

        total = self.db.scalar(
            select(func.count(OrganizationMember.id))
            .where(*filters)
        ) or 0

        statement = (
            select(OrganizationMember)
            .where(*filters)
            .order_by(
                OrganizationMember.joined_at.desc(),
                OrganizationMember.id.desc(),
            )
            .offset(offset)
            .limit(limit)
        )

        return list(
            self.db.scalars(statement).all()
        ), total

    def create_member(
        self,
        data: dict,
    ) -> OrganizationMember:

        member = OrganizationMember(**data)

        self.db.add(member)
        self.db.flush()

        return member

    def update_member(
        self,
        member: OrganizationMember,
        data: dict,
    ) -> OrganizationMember:

        for field, value in data.items():
            setattr(member, field, value)

        self.db.flush()

        return member

    def has_active_membership(
        self,
        organization_id: int,
        user_id: int,
    ) -> bool:

        statement = (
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
                OrganizationMember.organization_id
                == organization_id,
                OrganizationMember.user_id == user_id,
                OrganizationMember.is_active.is_(True),
                Organization.is_active.is_(True),
                User.is_active.is_(True),
                User.role == UserRole.ORGANIZATION,
            )
        )

        return self.db.scalar(statement) is not None
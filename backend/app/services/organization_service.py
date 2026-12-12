from math import ceil

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.organization import Organization
from app.models.organization_member import OrganizationMember
from app.models.user import UserRole

from app.repositories.organization_repository import (
    OrganizationRepository,
)

from app.schemas.common import (
    PaginationParams,
    PaginatedResponse,
    MessageResponse,
)

from app.schemas.organization import (
    OrganizationCreate,
    OrganizationUpdate,
    OrganizationResponse,
    OrganizationVerification,
    OrganizationMemberCreate,
    OrganizationMemberUpdate,
    OrganizationMemberResponse,
)

from app.utils.slug import generate_slug


class OrganizationService:

    def __init__(self, db: Session):

        self.db = db
        self.repository = OrganizationRepository(db)

    def _paginate(
        self,
        items,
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

    def _validate_unique(
        self,
        name: str,
        slug: str,
        exclude_id: int | None = None,
    ):

        existing_name = self.repository.get_by_name(name)

        if (
            existing_name
            and existing_name.id != exclude_id
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Organization name already exists",
            )

        existing_slug = self.repository.get_by_slug(slug)

        if (
            existing_slug
            and existing_slug.id != exclude_id
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Organization slug already exists",
            )

    def _generate_slug(
        self,
        name: str,
    ) -> str:

        slug = generate_slug(
            name,
            max_length=180,
        )

        if not slug:
            raise HTTPException(
                status_code=422,
                detail="Invalid organization name",
            )

        return slug

    def get_organization(
        self,
        organization_id: int,
        include_hidden: bool = False,
    ) -> Organization:

        organization = self.repository.get_by_id(
            organization_id
        )

        if organization is None:
            raise HTTPException(
                status_code=404,
                detail="Organization not found",
            )

        if not include_hidden and (
            not organization.is_active
            or not organization.is_verified
        ):
            raise HTTPException(
                status_code=404,
                detail="Organization not found",
            )

        return organization

    def get_organizations(
        self,
        pagination: PaginationParams,
        search: str | None = None,
        is_active: bool | None = True,
        is_verified: bool | None = True,
        organization_type: str | None = None,
    ) -> PaginatedResponse[OrganizationResponse]:

        organizations, total = self.repository.get_all(
            offset=pagination.offset,
            limit=pagination.limit,
            search=search,
            is_active=is_active,
            is_verified=is_verified,
            organization_type=organization_type,
        )

        return self._paginate(
            organizations,
            total,
            pagination,
            OrganizationResponse,
        )

    def get_my_organizations(
        self,
        user_id: int,
        pagination: PaginationParams,
    ) -> PaginatedResponse[OrganizationResponse]:

        organizations, total = (
            self.repository.get_by_user_id(
                user_id=user_id,
                offset=pagination.offset,
                limit=pagination.limit,
            )
        )

        return self._paginate(
            organizations,
            total,
            pagination,
            OrganizationResponse,
        )

    def create_organization(
        self,
        payload: OrganizationCreate,
    ) -> Organization:

        slug = self._generate_slug(payload.name)

        self._validate_unique(
            payload.name,
            slug,
        )

        data = payload.model_dump()

        data.update({
            "slug": slug,
            "is_active": True,
            "is_verified": False,
        })

        try:

            organization = self.repository.create(data)

            self.db.refresh(organization)
            self.db.commit()

            return organization

        except IntegrityError as exc:

            self.db.rollback()

            raise HTTPException(
                status_code=409,
                detail="Organization data conflicts with existing data",
            ) from exc

        except Exception:

            self.db.rollback()
            raise

    def update_organization(
        self,
        organization_id: int,
        payload: OrganizationUpdate,
    ) -> Organization:

        organization = self.get_organization(
            organization_id,
            include_hidden=True,
        )

        data = payload.model_dump(
            exclude_unset=True
        )

        if not data:
            return organization

        if "name" in data:

            slug = self._generate_slug(
                data["name"]
            )

            self._validate_unique(
                name=data["name"],
                slug=slug,
                exclude_id=organization.id,
            )

            data["slug"] = slug

        try:

            organization = self.repository.update(
                organization,
                data,
            )

            self.db.refresh(organization)
            self.db.commit()

            return organization

        except IntegrityError as exc:

            self.db.rollback()

            raise HTTPException(
                status_code=409,
                detail="Organization data conflicts with existing data",
            ) from exc

        except Exception:

            self.db.rollback()
            raise

    def verify_organization(
        self,
        organization_id: int,
        payload: OrganizationVerification,
    ) -> Organization:

        organization = self.get_organization(
            organization_id,
            include_hidden=True,
        )

        if payload.is_verified and not organization.is_active:
            raise HTTPException(
                status_code=409,
                detail="Inactive organization cannot be verified",
            )

        try:

            organization = self.repository.update(
                organization,
                {
                    "is_verified": payload.is_verified
                },
            )

            self.db.refresh(organization)
            self.db.commit()

            return organization

        except Exception:

            self.db.rollback()
            raise

    def deactivate_organization(
        self,
        organization_id: int,
    ) -> MessageResponse:

        organization = self.get_organization(
            organization_id,
            include_hidden=True,
        )

        if not organization.is_active:

            return MessageResponse(
                message="Organization is already inactive"
            )

        try:

            self.repository.update(
                organization,
                {"is_active": False},
            )

            self.db.commit()

            return MessageResponse(
                message="Organization deactivated successfully"
            )

        except Exception:

            self.db.rollback()
            raise

    # ==============================================
    # ORGANIZATION MEMBERSHIP
    # ==============================================

    def _validate_member_user(
        self,
        user_id: int,
    ):

        user = self.repository.get_user_by_id(
            user_id
        )

        if user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found",
            )

        if not user.is_active:
            raise HTTPException(
                status_code=409,
                detail="User account is inactive",
            )

        if user.role != UserRole.ORGANIZATION:
            raise HTTPException(
                status_code=422,
                detail="User must have organization role",
            )

        return user

    def get_member(
        self,
        organization_id: int,
        user_id: int,
    ) -> OrganizationMember:

        self.get_organization(
            organization_id,
            include_hidden=True,
        )

        member = self.repository.get_member(
            organization_id,
            user_id,
        )

        if member is None:
            raise HTTPException(
                status_code=404,
                detail="Organization member not found",
            )

        return member

    def get_members(
        self,
        organization_id: int,
        pagination: PaginationParams,
        is_active: bool | None = None,
    ) -> PaginatedResponse[OrganizationMemberResponse]:

        self.get_organization(
            organization_id,
            include_hidden=True,
        )

        members, total = self.repository.get_members(
            organization_id=organization_id,
            offset=pagination.offset,
            limit=pagination.limit,
            is_active=is_active,
        )

        return self._paginate(
            members,
            total,
            pagination,
            OrganizationMemberResponse,
        )

    def add_member(
        self,
        organization_id: int,
        payload: OrganizationMemberCreate,
    ) -> OrganizationMember:

        organization = self.get_organization(
            organization_id,
            include_hidden=True,
        )

        if not organization.is_active:
            raise HTTPException(
                status_code=409,
                detail="Organization is inactive",
            )

        self._validate_member_user(
            payload.user_id
        )

        existing_member = self.repository.get_member(
            organization_id,
            payload.user_id,
        )

        if existing_member:
            raise HTTPException(
                status_code=409,
                detail="Organization membership already exists",
            )

        try:

            member = self.repository.create_member({
                "organization_id": organization_id,
                "user_id": payload.user_id,
                "position": payload.position,
                "is_active": True,
            })

            self.db.refresh(member)
            self.db.commit()

            return member

        except IntegrityError as exc:

            self.db.rollback()

            raise HTTPException(
                status_code=409,
                detail="Organization membership conflicts with existing data",
            ) from exc

        except Exception:

            self.db.rollback()
            raise

    def update_member(
        self,
        organization_id: int,
        user_id: int,
        payload: OrganizationMemberUpdate,
    ) -> OrganizationMember:

        member = self.get_member(
            organization_id,
            user_id,
        )

        data = payload.model_dump(
            exclude_unset=True
        )

        if not data:
            return member

        if data.get("is_active") is True:

            organization = self.get_organization(
                organization_id,
                include_hidden=True,
            )

            if not organization.is_active:
                raise HTTPException(
                    status_code=409,
                    detail="Organization is inactive",
                )

            self._validate_member_user(user_id)

        try:

            member = self.repository.update_member(
                member,
                data,
            )

            self.db.refresh(member)
            self.db.commit()

            return member

        except Exception:

            self.db.rollback()
            raise

    def deactivate_member(
        self,
        organization_id: int,
        user_id: int,
    ) -> MessageResponse:

        member = self.get_member(
            organization_id,
            user_id,
        )

        if not member.is_active:

            return MessageResponse(
                message="Organization member is already inactive"
            )

        try:

            self.repository.update_member(
                member,
                {"is_active": False},
            )

            self.db.commit()

            return MessageResponse(
                message="Organization member deactivated successfully"
            )

        except Exception:

            self.db.rollback()
            raise
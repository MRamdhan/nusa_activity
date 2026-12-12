from math import ceil

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.category import Category

from app.repositories.category_repository import (
    CategoryRepository,
)

from app.schemas.category import (
    CategoryCreate,
    CategoryResponse,
    CategoryUpdate,
)

from app.schemas.common import (
    MessageResponse,
    PaginatedResponse,
    PaginationParams,
)

from app.utils.slug import generate_slug


class CategoryService:

    def __init__(self, db: Session):
        self.db = db

        self.repository = CategoryRepository(db)

    def get_category(
        self,
        category_id: int,
        include_inactive: bool = False,
    ) -> Category:

        category = self.repository.get_by_id(
            category_id
        )

        if category is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found",
            )

        if (
            not include_inactive
            and not category.is_active
        ):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found",
            )

        return category

    def get_categories(
        self,
        pagination: PaginationParams,
        search: str | None = None,
        is_active: bool | None = True,
    ) -> PaginatedResponse[CategoryResponse]:

        categories, total = self.repository.get_all(
            offset=pagination.offset,
            limit=pagination.limit,
            search=search,
            is_active=is_active,
        )

        total_pages = ceil(
            total / pagination.page_size
        )

        return PaginatedResponse[CategoryResponse](
            items=[
                CategoryResponse.model_validate(
                    category
                )
                for category in categories
            ],
            total=total,
            page=pagination.page,
            page_size=pagination.page_size,
            total_pages=total_pages,
            has_next=(
                pagination.page < total_pages
            ),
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
    ) -> None:

        existing_name = (
            self.repository.get_by_name(name)
        )

        if (
            existing_name is not None
            and existing_name.id != exclude_id
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Category name already exists",
            )

        existing_slug = (
            self.repository.get_by_slug(slug)
        )

        if (
            existing_slug is not None
            and existing_slug.id != exclude_id
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Category slug already exists",
            )

    def create_category(
        self,
        payload: CategoryCreate,
    ) -> Category:

        slug = generate_slug(
            payload.name,
            max_length=120,
        )

        if not slug:
            raise HTTPException(
                status_code=422,
                detail="Invalid category name",
            )

        self._validate_unique(
            name=payload.name,
            slug=slug,
        )

        data = payload.model_dump()

        data["slug"] = slug

        try:
            category = self.repository.create(
                data
            )

            self.db.commit()

            self.db.refresh(category)

            return category

        except IntegrityError as exc:
            self.db.rollback()

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Category data conflicts with existing data",
            ) from exc

        except Exception:
            self.db.rollback()
            raise

    def update_category(
        self,
        category_id: int,
        payload: CategoryUpdate,
    ) -> Category:

        category = self.get_category(
            category_id,
            include_inactive=True,
        )

        data = payload.model_dump(
            exclude_unset=True
        )

        if not data:
            return category

        if "name" in data:

            slug = generate_slug(
                data["name"],
                max_length=120,
            )

            if not slug:
                raise HTTPException(
                    status_code=422,
                    detail="Invalid category name",
                )

            self._validate_unique(
                name=data["name"],
                slug=slug,
                exclude_id=category.id,
            )

            data["slug"] = slug

        try:
            category = self.repository.update(
                category,
                data,
            )

            self.db.commit()

            self.db.refresh(category)

            return category

        except IntegrityError as exc:
            self.db.rollback()

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Category data conflicts with existing data",
            ) from exc

        except Exception:
            self.db.rollback()
            raise

    def deactivate_category(
        self,
        category_id: int,
    ) -> MessageResponse:

        category = self.get_category(
            category_id,
            include_inactive=True,
        )

        if not category.is_active:
            return MessageResponse(
                message="Category is already inactive"
            )

        try:
            self.repository.update(
                category,
                {"is_active": False},
            )

            self.db.commit()

            return MessageResponse(
                message="Category deactivated successfully"
            )

        except Exception:
            self.db.rollback()
            raise
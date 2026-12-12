from sqlalchemy import (
    func,
    or_,
    select,
)
from sqlalchemy.orm import Session

from app.models.category import Category


class CategoryRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(
        self,
        category_id: int,
    ) -> Category | None:

        statement = select(Category).where(
            Category.id == category_id
        )

        return self.db.scalar(statement)

    def get_by_name(
        self,
        name: str,
    ) -> Category | None:

        statement = select(Category).where(
            Category.name == name
        )

        return self.db.scalar(statement)

    def get_by_slug(
        self,
        slug: str,
    ) -> Category | None:

        statement = select(Category).where(
            Category.slug == slug
        )

        return self.db.scalar(statement)

    def get_all(
        self,
        offset: int = 0,
        limit: int = 10,
        search: str | None = None,
        is_active: bool | None = True,
    ) -> tuple[list[Category], int]:

        filters = []

        if is_active is not None:
            filters.append(
                Category.is_active == is_active
            )

        if search:
            keyword = search.strip()

            if keyword:
                filters.append(
                    or_(
                        Category.name.contains(
                            keyword,
                            autoescape=True,
                        ),
                        Category.description.contains(
                            keyword,
                            autoescape=True,
                        ),
                    )
                )

        count_statement = (
            select(func.count(Category.id))
            .where(*filters)
        )

        total = self.db.scalar(
            count_statement
        ) or 0

        statement = (
            select(Category)
            .where(*filters)
            .order_by(
                Category.name.asc(),
                Category.id.asc(),
            )
            .offset(offset)
            .limit(limit)
        )

        categories = list(
            self.db.scalars(statement).all()
        )

        return categories, total

    def create(
        self,
        data: dict,
    ) -> Category:

        category = Category(**data)

        self.db.add(category)

        self.db.flush()

        return category

    def update(
        self,
        category: Category,
        data: dict,
    ) -> Category:

        for field, value in data.items():
            setattr(
                category,
                field,
                value,
            )

        self.db.flush()

        return category
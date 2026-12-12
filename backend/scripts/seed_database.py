import sys

from sqlalchemy.exc import SQLAlchemyError

from app.database.session import SessionLocal
from app.database.seeders.category_seeder import (
    seed_categories,
)


def main() -> int:
    print("=" * 60)
    print("NusaActivity Database Seeder")
    print("=" * 60)

    with SessionLocal() as db:
        try:
            print("\nSeeding activity categories...\n")

            category_result = seed_categories(db)

            db.commit()

            print("\n" + "=" * 60)
            print("SEEDING COMPLETED SUCCESSFULLY")
            print("=" * 60)

            print(
                f"Created : "
                f"{category_result['created']}"
            )

            print(
                f"Skipped : "
                f"{category_result['skipped']}"
            )

            print(
                f"Total   : "
                f"{category_result['total']}"
            )

            print("=" * 60)

            return 0

        except SQLAlchemyError as error:
            db.rollback()

            print("\n" + "=" * 60)
            print("DATABASE SEEDING FAILED")
            print("=" * 60)

            print(f"Error: {error}")

            return 1

        except Exception as error:
            db.rollback()

            print(f"Unexpected error: {error}")

            return 1


if __name__ == "__main__":
    sys.exit(main())
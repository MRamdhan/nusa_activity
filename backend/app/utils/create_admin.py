from getpass import getpass

from pydantic import EmailStr, TypeAdapter, ValidationError

from app.core.security import hash_password
from app.database.session import SessionLocal
from app.models.user import UserRole
from app.repositories.user_repository import UserRepository

def create_admin():

    print("=" * 45)
    print("NusaActivity - Create Administrator")
    print("=" * 45)

    name = input("Nama administrator: ").strip()
    email = input("Email administrator: ").strip().lower()

    if not 3 <= len(name) <= 150:

        print("Nama harus memiliki 3-150 karakter.")
        return

    try:

        email = str(
            TypeAdapter(EmailStr).validate_python(email)
        ).lower()

    except ValidationError:

        print("Format email tidak valid.")
        return

    if len(email) > 255:

        print("Email terlalu panjang.")
        return

    password = getpass("Password administrator: ")

    confirmation = getpass(
        "Konfirmasi password: "
    )

    if password != confirmation:

        print("Konfirmasi password tidak sesuai.")
        return

    if not 12 <= len(password) <= 128:

        print("Password harus memiliki 12-128 karakter.")
        return

    with SessionLocal() as db:

        repository = UserRepository(db)

        existing_user = repository.get_by_email(
            email
        )

        if existing_user:

            print("Email sudah terdaftar.")
            return

        try:

            user = repository.create(
                name=name,
                email=email,
                password_hash=hash_password(password),
                role=UserRole.ADMIN,
            )

            print("\nAdministrator berhasil dibuat.")
            print(f"ID    : {user.id}")
            print(f"Nama  : {user.name}")
            print(f"Email : {user.email}")
            print(f"Role  : {user.role.value}")

        except Exception:

            db.rollback()
            raise

if __name__ == "__main__":
    create_admin()
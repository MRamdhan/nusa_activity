from fastapi import HTTPException, status

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
)

from app.models.user import User, UserRole
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate
from app.schemas.auth import TokenResponse


DUMMY_PASSWORD_HASH = hash_password(
    "dummy-password-not-used-by-any-account"
)


class AuthService:

    def __init__(self, db: Session):

        self.db = db
        self.user_repository = UserRepository(db)

    def register(self, data: UserCreate) -> User:

        name = data.name.strip()
        email = str(data.email).strip().lower()

        if len(name) < 3:

            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Nama minimal 3 karakter",
            )

        existing_user = self.user_repository.get_by_email(
            email
        )

        if existing_user:

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email sudah terdaftar",
            )

        try:

            return self.user_repository.create(
                name=name,
                email=email,
                password_hash=hash_password(
                    data.password
                ),
                role=UserRole.STUDENT,
            )

        except IntegrityError:

            self.db.rollback()

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Data pengguna sudah terdaftar",
            )

    def login(
        self,
        email: str,
        password: str,
    ) -> TokenResponse:

        user = self.user_repository.get_by_email(email)

        stored_hash = (
            user.password_hash
            if user is not None
            else DUMMY_PASSWORD_HASH
        )

        password_valid = verify_password(
            password,
            stored_hash,
        )

        if (
            user is None
            or not password_valid
            or not user.is_active
        ):

            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Email atau password tidak valid",
                headers={
                    "WWW-Authenticate": "Bearer"
                },
            )

        access_token = create_access_token(
            subject=str(user.id),
        )

        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user=user,
        )
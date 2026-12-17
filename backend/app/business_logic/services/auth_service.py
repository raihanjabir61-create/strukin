"""Service autentikasi (registrasi, login, password hashing, JWT)."""

from datetime import datetime, timedelta, timezone
import bcrypt
import jwt

from app.business_logic.exceptions import AuthenticationError, DuplicateResourceError
from app.business_logic.interfaces.repositories import IUserRepository
from app.config import settings
from app.models.entities import User


class AuthService:
    ALGORITHM = "HS256"

    def __init__(self, user_repo: IUserRepository) -> None:
        self._users = user_repo

    @staticmethod
    def hash_password(password: str) -> str:
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")

    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))

    @classmethod
    def create_access_token(cls, user_id: int, email: str) -> str:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        payload = {
            "sub": str(user_id),
            "email": email,
            "exp": expire,
        }
        return jwt.encode(payload, settings.SECRET_TOKEN, algorithm=cls.ALGORITHM)

    @classmethod
    def decode_access_token(cls, token: str) -> int:
        try:
            payload = jwt.decode(token, settings.SECRET_TOKEN, algorithms=[cls.ALGORITHM])
            return int(payload["sub"])
        except Exception as exc:
            raise AuthenticationError("Token tidak valid atau sudah kedaluwarsa.") from exc

    def register(self, name: str, email: str, password: str) -> tuple[User, str]:
        normalized_email = email.strip().lower()
        if self._users.get_by_email(normalized_email):
            raise DuplicateResourceError("Email sudah terdaftar.")
        password_hash = self.hash_password(password)
        user = self._users.create(name=name.strip(), email=normalized_email, password_hash=password_hash)
        token = self.create_access_token(user.id, user.email)
        return user, token

    def login(self, email: str, password: str) -> tuple[User, str]:
        normalized_email = email.strip().lower()
        user = self._users.get_by_email(normalized_email)
        if not user or not self.verify_password(password, user.password_hash):
            raise AuthenticationError("Email atau password salah.")
        token = self.create_access_token(user.id, user.email)
        return user, token

    def get_user_by_id(self, user_id: int) -> User:
        user = self._users.get_by_id(user_id)
        if not user:
            raise AuthenticationError("Pengguna tidak ditemukan.")
        return user

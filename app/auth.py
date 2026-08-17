import os
from datetime import datetime, timedelta, timezone

import jwt
from passlib.context import CryptContext
from dotenv import load_dotenv

load_dotenv()

# ---- Vấn đề #1 đã sửa: dùng bcrypt để hash & verify mật khẩu ----
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain_password: str) -> str:
    return pwd_context.hash(plain_password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    return pwd_context.verify(plain_password, password_hash)


# ---- Vấn đề #2 đã sửa: secret key lấy từ biến môi trường, không hardcode ----
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))

if not JWT_SECRET_KEY:
    raise RuntimeError(
        "JWT_SECRET_KEY chưa được cấu hình. Hãy tạo file .env từ .env.example "
        "và điền secret key ngẫu nhiên, đủ mạnh."
    )


def create_access_token(user_id: int, role: str) -> str:
    # ---- Vấn đề #3 đã sửa: KHÔNG đưa password vào payload ----
    # ---- Vấn đề #6 đã sửa: thêm "exp" để token có thời hạn ----
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "role": role,
        "iat": now,
        "exp": now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> dict:
    return jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])

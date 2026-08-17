"""
Vấn đề #5 đã sửa: chống brute-force bằng cách khóa tạm thời tài khoản
sau N lần đăng nhập sai liên tiếp.

Bản demo này lưu trực tiếp trên bảng User (failed_login_attempts, locked_until)
để không phụ thuộc Redis. Trong hệ thống production nên dùng Redis
(counter theo email + theo IP) để chịu tải tốt hơn và tách khỏi DB chính.
"""
import os
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from .models import User

MAX_LOGIN_ATTEMPTS = int(os.getenv("MAX_LOGIN_ATTEMPTS", "5"))
LOGIN_LOCKOUT_MINUTES = int(os.getenv("LOGIN_LOCKOUT_MINUTES", "15"))


def is_locked(user: User) -> bool:
    if user.locked_until is None:
        return False
    locked_until = user.locked_until
    if locked_until.tzinfo is None:
        locked_until = locked_until.replace(tzinfo=timezone.utc)
    return locked_until > datetime.now(timezone.utc)


def register_failed_attempt(db: Session, user: User) -> None:
    user.failed_login_attempts += 1
    if user.failed_login_attempts >= MAX_LOGIN_ATTEMPTS:
        user.locked_until = datetime.now(timezone.utc) + timedelta(
            minutes=LOGIN_LOCKOUT_MINUTES
        )
        user.failed_login_attempts = 0
    db.commit()


def reset_attempts(db: Session, user: User) -> None:
    user.failed_login_attempts = 0
    user.locked_until = None
    db.commit()

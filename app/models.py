from sqlalchemy import Column, Integer, String, DateTime
from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)

    # Vấn đề #1 đã sửa: KHÔNG lưu password gốc, chỉ lưu bcrypt hash
    password_hash = Column(String, nullable=False)

    role = Column(String, default="user", nullable=False)

    # Vấn đề #5 đã sửa: dữ liệu phục vụ rate limiting / account lockout
    failed_login_attempts = Column(Integer, default=0, nullable=False)
    locked_until = Column(DateTime, nullable=True)

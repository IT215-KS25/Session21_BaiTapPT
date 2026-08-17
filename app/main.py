import logging

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from . import models
from .database import engine, get_db
from .schemas import LoginRequest, LoginResponse, RegisterRequest
from .auth import hash_password, verify_password, create_access_token
from .rate_limiter import is_locked, register_failed_attempt, reset_attempts

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Secure Login Demo")

# Vấn đề #7 đã sửa (một phần): log audit đăng nhập, KHÔNG log mật khẩu
logger = logging.getLogger("auth")
logging.basicConfig(level=logging.INFO)


@app.post("/register", response_model=LoginResponse, status_code=201)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    """Route phụ để tạo user test — không có trong yêu cầu gốc,
    thêm vào để bro có thể tự tạo tài khoản và thử /login."""
    existing = db.query(models.User).filter(models.User.email == data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email đã tồn tại")

    user = models.User(
        email=data.email,
        password_hash=hash_password(data.password),
        role="user",
    )
    db.add(user)
    db.commit()
    return LoginResponse(success=True, message="Đăng ký thành công")


@app.post("/login", response_model=LoginResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == data.email).first()

    # ---- Vấn đề #4 đã sửa: thông báo lỗi chung chung, tránh user enumeration ----
    generic_error = LoginResponse(
        success=False, message="Email hoặc mật khẩu không chính xác"
    )

    if user is None:
        logger.info("Login failed (unknown email) email=%s", data.email)
        return generic_error

    # ---- Vấn đề #5 đã sửa: chặn brute-force bằng account lockout ----
    if is_locked(user):
        logger.warning("Login blocked (account locked) email=%s", data.email)
        return LoginResponse(
            success=False,
            message="Tài khoản tạm thời bị khóa do đăng nhập sai nhiều lần. "
            "Vui lòng thử lại sau.",
        )

    # ---- Vấn đề #1 đã sửa: verify bằng bcrypt thay vì so sánh plaintext ----
    if not verify_password(data.password, user.password_hash):
        register_failed_attempt(db, user)
        logger.info("Login failed (wrong password) email=%s", data.email)
        return generic_error

    reset_attempts(db, user)

    # ---- Vấn đề #2, #3, #6 đã sửa trong auth.create_access_token ----
    token = create_access_token(user_id=user.id, role=user.role)

    logger.info("Login success email=%s", data.email)
    return LoginResponse(success=True, access_token=token)

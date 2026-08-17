from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    # Vấn đề #7 đã sửa: validate format email, giới hạn độ dài password
    # tránh payload quá lớn (DoS) hoặc rác dữ liệu
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginResponse(BaseModel):
    success: bool
    message: str | None = None
    access_token: str | None = None
    token_type: str | None = "bearer"

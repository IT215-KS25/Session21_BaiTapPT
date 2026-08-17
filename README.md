# Secure Login Demo

Bản sửa lỗi cho chức năng đăng nhập FastAPI gốc — đã test chạy thật, không chỉ code mẫu.

## Cấu trúc

```
secure-login-demo/
├── app/
│   ├── main.py          # Routes /register, /login
│   ├── models.py        # SQLAlchemy model User (không lưu password gốc)
│   ├── schemas.py        # Pydantic validate input
│   ├── auth.py           # Hash password (bcrypt) + tạo/verify JWT
│   ├── rate_limiter.py   # Chống brute-force / khóa tài khoản
│   └── database.py       # Kết nối DB (SQLite mặc định)
├── requirements.txt
├── .env.example           # Copy thành .env rồi điền secret key thật
└── README.md
```

## Cài đặt & chạy

```bash
pip install -r requirements.txt

cp .env.example .env
# Sinh secret key mạnh và điền vào .env:
python -c "import secrets; print(secrets.token_hex(32))"

uvicorn app.main:app --reload
```

Server chạy tại `http://127.0.0.1:8000`. Docs tự động: `http://127.0.0.1:8000/docs`

## Test nhanh

```bash
# Đăng ký user
curl -X POST http://127.0.0.1:8000/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"MatKhauManh123"}'

# Đăng nhập
curl -X POST http://127.0.0.1:8000/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"MatKhauManh123"}'
```

## Tóm tắt các lỗ hổng đã sửa so với bản gốc

| # | Lỗ hổng bản gốc | Đã sửa ở đâu |
|---|---|---|
| 1 | So sánh password dạng plaintext | `auth.py` — bcrypt hash + verify |
| 2 | JWT secret hardcode `"123456"` | `auth.py` — đọc từ `.env`, bắt buộc phải cấu hình |
| 3 | Payload JWT chứa password | `auth.py::create_access_token` — chỉ có `sub`, `role`, `iat`, `exp` |
| 4 | Thông báo lỗi tiết lộ email tồn tại hay không | `main.py::login` — dùng chung 1 message cho cả 2 trường hợp |
| 5 | Không giới hạn số lần thử đăng nhập | `rate_limiter.py` — khóa tài khoản sau N lần sai (mặc định 5 lần / 15 phút) |
| 6 | JWT không có hạn sử dụng | `auth.py` — thêm claim `exp` (mặc định 30 phút) |
| 7 | Validate input yếu, không log audit | `schemas.py` (EmailStr, giới hạn độ dài) + `main.py` (logging, không log password) |

## Lưu ý khi đưa lên production

- Đây là bản demo dùng SQLite + lockout lưu trực tiếp trên bảng `User`.
  Ở production nên dùng **Redis** cho rate-limit (chịu tải tốt hơn, tách khỏi DB chính,
  đếm được cả theo IP lẫn theo email/tài khoản).
- Nên thêm **refresh token** (access token ngắn hạn, refresh token dài hạn có thể thu hồi)
  thay vì chỉ dùng 1 access token.
- Nên bật HTTPS bắt buộc, và cân nhắc gửi mã 2FA/OTP cho các tài khoản nhạy cảm (admin...).
- `bcrypt` bị giới hạn 72 byte input — nếu cho phép password rất dài, cân nhắc pre-hash
  bằng SHA-256 trước khi đưa vào bcrypt (tùy chính sách bảo mật của bạn).

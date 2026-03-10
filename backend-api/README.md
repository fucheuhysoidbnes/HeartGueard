# HeartGuard Backend

API server cho ứng dụng dự đoán nguy cơ bệnh tim, xây dựng bằng **FastAPI + MySQL**.

## Cấu trúc thư mục

```
heartguard_backend/
├── main.py               # Entrypoint FastAPI
├── config.py             # Cấu hình (đọc từ .env)
├── database.py           # Kết nối MySQL / SQLAlchemy
├── models.py             # ORM models (Users, Predictions, OtpTokens)
├── schemas.py            # Pydantic schemas (Request/Response)
├── utils.py              # JWT, bcrypt, OTP helper
├── email_service.py      # Gửi email OTP qua Gmail SMTP
├── requirements.txt
├── .env.example          ← Sao chép thành .env và điền thông tin
└── routers/
    ├── auth.py           # Đăng ký, đăng nhập, OTP, quên mật khẩu
    ├── predict.py        # Dự đoán bệnh tim (tích hợp MLP model)
    └── history.py        # Lịch sử & biểu đồ xu hướng
```

## Hướng dẫn cài đặt

### Bước 1 — Cài thư viện
```bash
cd heartguard_backend
pip install -r requirements.txt
```

### Bước 2 — Tạo file .env
```bash
copy .env.example .env   # Windows
# hoặc
cp .env.example .env     # Mac/Linux
```
Mở `.env` và điền thông tin thật (MySQL password, Gmail App Password, đường dẫn model).

### Bước 3 — Khởi tạo Database
Chạy file `heartguard_database.sql` trong MySQL Workbench (đã có ở bước trước).

### Bước 4 — Chạy server
```bash
uvicorn main:app --reload --port 8000
```

Truy cập **http://localhost:8000/docs** để xem và test toàn bộ API trực tiếp trên Swagger UI.

## Tóm tắt API Endpoints

| Method | Endpoint | Mô tả |
|--------|----------|-------|
| POST | `/api/auth/register` | Đăng ký → gửi OTP |
| POST | `/api/auth/verify-otp` | Xác thực OTP |
| POST | `/api/auth/login` | Đăng nhập → nhận JWT token |
| POST | `/api/auth/forgot-password` | Quên mật khẩu → gửi OTP |
| POST | `/api/auth/reset-password` | Đặt lại mật khẩu |
| POST | `/api/predict` | **Dự đoán nguy cơ bệnh tim** (cần JWT) |
| GET  | `/api/history` | Lịch sử dự đoán (cần JWT) |
| GET  | `/api/history/trend` | Dữ liệu biểu đồ xu hướng (cần JWT) |

## Logic Checkbox is_self

```
is_self = true  → age & sex lấy từ profile user → KẾT QUẢ ĐƯỢC LƯU vào DB
is_self = false → age & sex nhập tay → KẾT QUẢ KHÔNG LƯU vào DB
```

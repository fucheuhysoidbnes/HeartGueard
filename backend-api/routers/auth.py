# -*- coding: utf-8 -*-
"""
Router: Xác thực người dùng
Các endpoint: đăng ký, xác thực OTP, đăng nhập, quên mật khẩu
"""

from datetime import datetime
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import User, OtpToken
from schemas import (
    RegisterRequest, VerifyOtpRequest, LoginRequest,
    ForgotPasswordRequest, ResetPasswordRequest, TokenResponse,
)
from utils import hash_password, verify_password, create_access_token, generate_otp, otp_expires_at
from email_service import send_otp_email

router = APIRouter()
VN_TZ = ZoneInfo("Asia/Ho_Chi_Minh")


# ─────────────────────────────────────────────
# POST /api/auth/register
# Bước 1: Nhận thông tin, gửi OTP
# ─────────────────────────────────────────────
@router.post("/register", status_code=202)
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == req.email).first()
    if existing and existing.is_verified:
        raise HTTPException(status_code=409, detail="Email đã được đăng ký")

    if not existing:
        user = User(
            email         = req.email,
            password_hash = hash_password(req.password),
            full_name     = req.full_name,
            age           = req.age,
            sex           = req.sex,
            is_verified   = False,
        )
        db.add(user)
    else:
        existing.password_hash = hash_password(req.password)
        existing.full_name     = req.full_name
        existing.age           = req.age
        existing.sex           = req.sex

    otp = generate_otp()
    token = OtpToken(
        email      = req.email,
        otp_code   = otp,
        otp_type   = "REGISTER",
        expires_at = otp_expires_at(minutes=10),
    )
    db.add(token)
    db.commit()

    send_otp_email(req.email, otp, "REGISTER")
    return {"message": f"Mã OTP đã được gửi đến {req.email}"}


# ─────────────────────────────────────────────
# POST /api/auth/verify-otp
# Bước 2: Xác thực OTP → kích hoạt tài khoản
# ─────────────────────────────────────────────
@router.post("/verify-otp")
def verify_otp(req: VerifyOtpRequest, db: Session = Depends(get_db)):
    now = datetime.now(VN_TZ)

    token = (
        db.query(OtpToken)
        .filter(
            OtpToken.email      == req.email,
            OtpToken.otp_code   == req.otp_code,
            OtpToken.otp_type   == req.otp_type,
            OtpToken.is_used    == False,
            OtpToken.expires_at > now,
        )
        .order_by(OtpToken.created_at.desc())
        .first()
    )

    if not token:
        raise HTTPException(status_code=400, detail="OTP không hợp lệ hoặc đã hết hạn")

    token.is_used = True

    if req.otp_type == "REGISTER":
        user = db.query(User).filter(User.email == req.email).first()
        if not user:
            raise HTTPException(status_code=404, detail="Không tìm thấy tài khoản")
        user.is_verified = True

    db.commit()
    return {"message": "Xác thực thành công"}


# ─────────────────────────────────────────────
# POST /api/auth/login
# ─────────────────────────────────────────────
@router.post("/login", response_model=TokenResponse)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email).first()

    if not user or not user.password_hash:
        raise HTTPException(status_code=401, detail="Email hoặc mật khẩu không đúng")
    if not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Email hoặc mật khẩu không đúng")
    if not user.is_verified:
        raise HTTPException(status_code=403, detail="Tài khoản chưa xác thực email")

    token = create_access_token({"user_id": user.user_id, "email": user.email})

    return TokenResponse(
        access_token = token,
        user_id      = user.user_id,
        email        = user.email,
        full_name    = user.full_name,
        age          = user.age,    # ← Thêm dòng này
        sex          = user.sex,
    )


# ─────────────────────────────────────────────
# POST /api/auth/forgot-password
# Gửi OTP để reset mật khẩu
# ─────────────────────────────────────────────
@router.post("/forgot-password", status_code=202)
def forgot_password(req: ForgotPasswordRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email).first()
    if user:
        otp = generate_otp()
        token = OtpToken(
            email      = req.email,
            otp_code   = otp,
            otp_type   = "RESET_PASSWORD",
            expires_at = otp_expires_at(minutes=10),
        )
        db.add(token)
        db.commit()
        send_otp_email(req.email, otp, "RESET_PASSWORD")

    return {"message": "Nếu email tồn tại, mã OTP đã được gửi"}


# ─────────────────────────────────────────────
# POST /api/auth/reset-password
# Xác thực OTP + đặt mật khẩu mới
# ─────────────────────────────────────────────
@router.post("/reset-password")
def reset_password(req: ResetPasswordRequest, db: Session = Depends(get_db)):
    now = datetime.now(VN_TZ)  # ← Fix: dùng VN_TZ thay vì timezone.utc

    token = (
        db.query(OtpToken)
        .filter(
            OtpToken.email      == req.email,
            OtpToken.otp_code   == req.otp_code,
            OtpToken.otp_type   == "RESET_PASSWORD",
            OtpToken.is_used    == False,
            OtpToken.expires_at > now,
        )
        .order_by(OtpToken.created_at.desc())
        .first()
    )

    if not token:
        raise HTTPException(status_code=400, detail="OTP không hợp lệ hoặc đã hết hạn")

    user = db.query(User).filter(User.email == req.email).first()
    if not user:
        raise HTTPException(status_code=404, detail="Không tìm thấy tài khoản")

    token.is_used      = True
    user.password_hash = hash_password(req.new_password)
    db.commit()

    return {"message": "Đặt lại mật khẩu thành công. Vui lòng đăng nhập lại."}
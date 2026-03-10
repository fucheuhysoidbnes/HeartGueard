# -*- coding: utf-8 -*-
"""
Pydantic Schemas — validate dữ liệu vào/ra cho từng API
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


# ============================================================
# AUTH SCHEMAS
# ============================================================

class RegisterRequest(BaseModel):
    email:     EmailStr
    password:  str = Field(min_length=6)
    full_name: Optional[str] = None
    age:       Optional[int] = Field(None, ge=1, le=120)
    sex:       Optional[int] = Field(None, ge=0, le=1)  # 1=Nam, 0=Nữ


class VerifyOtpRequest(BaseModel):
    email:    EmailStr
    otp_code: str = Field(min_length=6, max_length=6)
    otp_type: str = "REGISTER"  # hoặc "RESET_PASSWORD"


class LoginRequest(BaseModel):
    email:    EmailStr
    password: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    email:        EmailStr
    otp_code:     str = Field(min_length=6, max_length=6)
    new_password: str = Field(min_length=6)


class TokenResponse(BaseModel):
    access_token: str
    token_type:   str = "bearer"
    user_id:      int
    email:        str
    full_name:    Optional[str]
    age:          Optional[int] = None   # ← Thêm dòng này
    sex:          Optional[int] = None   # ← Thêm dòng này


class SocialLoginRequest(BaseModel):
    """Đăng nhập bằng Google hoặc Facebook — gửi access_token của bên thứ 3"""
    provider:      str   # "google" hoặc "facebook"
    access_token:  str


# ============================================================
# PREDICT SCHEMAS
# ============================================================

class PredictRequest(BaseModel):
    """
    13 thông số đầu vào — khớp với FEATURE_COLUMNS trong config.py của model gốc
    is_self = True  → lưu vào DB
    is_self = False → chỉ trả kết quả, không lưu
    """
    # Khi is_self=True, backend tự lấy age & sex từ token → 2 field này là Optional
    age:      Optional[int]   = Field(None, ge=1,  le=120)
    sex:      Optional[int]   = Field(None, ge=0,  le=1)
    cp:       int             = Field(..., ge=0,   le=3)
    trestbps: int             = Field(..., ge=80,  le=250)
    chol:     int             = Field(..., ge=100, le=600)
    fbs:      int             = Field(..., ge=0,   le=1)
    restecg:  int             = Field(..., ge=0,   le=2)
    thalach:  int             = Field(..., ge=60,  le=220)
    exang:    int             = Field(..., ge=0,   le=1)
    oldpeak:  float           = Field(..., ge=0.0, le=10.0)
    slope:    int             = Field(..., ge=0,   le=2)
    ca:       int             = Field(..., ge=0,   le=3)
    thal:     int             = Field(..., ge=1,   le=3)
    is_self:  bool            = True


class WarningItem(BaseModel):
    field:   str
    message: str
    value:   float


class PredictResponse(BaseModel):
    risk_score:      float         # 0.0 – 100.0 (%)
    risk_label:      str           # "LOW" | "MEDIUM" | "HIGH"
    label:           int           # 0 hoặc 1
    warnings:        list[WarningItem]
    recommendations: list[str]
    saved:           bool          # True nếu đã lưu vào DB


# ============================================================
# HISTORY SCHEMAS
# ============================================================

class PredictionItem(BaseModel):
    predict_id: int
    age:        int
    sex:        int
    risk_score: float
    risk_label: str
    created_at: datetime

    class Config:
        from_attributes = True


class HistoryResponse(BaseModel):
    total:   int
    records: list[PredictionItem]


class TrendPoint(BaseModel):
    date:       str
    risk_score: float


class TrendResponse(BaseModel):
    points: list[TrendPoint]
    

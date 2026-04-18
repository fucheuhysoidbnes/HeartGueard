# -*- coding: utf-8 -*-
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
    sex:       Optional[int] = Field(None, ge=0, le=1)


class VerifyOtpRequest(BaseModel):
    email:    EmailStr
    otp_code: str = Field(min_length=6, max_length=6)
    otp_type: str = "REGISTER"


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
    age:          Optional[int] = None
    sex:          Optional[int] = None


class SocialLoginRequest(BaseModel):
    provider:     str
    access_token: str


# ============================================================
# PREDICT SCHEMAS
# ============================================================

class PredictRequest(BaseModel):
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
    risk_score:      float
    risk_label:      str
    label:           int
    warnings:        list[WarningItem]
    recommendations: list[str]
    saved:           bool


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


# ── MỚI: Schema trả về đầy đủ thông tin 1 lần dự đoán ──
class PredictionDetail(BaseModel):
    predict_id:      int
    age:             int
    sex:             int
    cp:              int
    trestbps:        int
    chol:            int
    fbs:             int
    restecg:         int
    thalach:         int
    exang:           int
    oldpeak:         float
    slope:           int
    ca:              int
    thal:            int
    risk_score:      float
    risk_label:      str
    is_self:         bool
    warnings:        list[WarningItem]
    recommendations: list[str]
    created_at:      datetime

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
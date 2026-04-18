# -*- coding: utf-8 -*-
"""
ORM Models — ánh xạ trực tiếp với các bảng trong heart_guard_db
"""

from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, SmallInteger, Float,
    DateTime, Boolean, Enum, ForeignKey, DECIMAL
)
from sqlalchemy.orm import relationship
from database import Base


class User(Base):
    __tablename__ = "users"

    user_id       = Column(Integer, primary_key=True, autoincrement=True)
    email         = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=True)
    full_name     = Column(String(100), nullable=True)
    age           = Column(SmallInteger, nullable=True)
    sex           = Column(Boolean, nullable=True)        # 1=Nam, 0=Nữ
    google_id     = Column(String(255), unique=True, nullable=True)
    facebook_id   = Column(String(255), unique=True, nullable=True)
    is_verified   = Column(Boolean, default=False, nullable=False)
    created_at    = Column(DateTime, default=datetime.utcnow)
    updated_at    = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    predictions   = relationship("Prediction", back_populates="user", cascade="all, delete")


class OtpToken(Base):
    __tablename__ = "otp_tokens"

    otp_id     = Column(Integer, primary_key=True, autoincrement=True)
    email      = Column(String(255), nullable=False)
    otp_code   = Column(String(6), nullable=False)
    otp_type   = Column(Enum("REGISTER", "RESET_PASSWORD"), nullable=False)
    is_used    = Column(Boolean, default=False, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class Prediction(Base):
    __tablename__ = "predictions"

    predict_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id    = Column(Integer, ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)

    # 13 thông số đầu vào — khớp với FEATURE_COLUMNS trong config.py gốc
    age        = Column(SmallInteger, nullable=False)
    sex        = Column(Boolean,      nullable=False)
    cp         = Column(SmallInteger, nullable=False)
    trestbps   = Column(SmallInteger, nullable=False)
    chol       = Column(SmallInteger, nullable=False)
    fbs        = Column(Boolean,      nullable=False)
    restecg    = Column(SmallInteger, nullable=False)
    thalach    = Column(SmallInteger, nullable=False)
    exang      = Column(Boolean,      nullable=False)
    oldpeak    = Column(DECIMAL(4, 2),nullable=False)
    slope      = Column(SmallInteger, nullable=False)
    ca         = Column(SmallInteger, nullable=False)
    thal       = Column(SmallInteger, nullable=False)

    # Kết quả
    risk_score = Column(DECIMAL(5, 2), nullable=False)   # VD: 72.45 (%)
    risk_label = Column(Enum("LOW", "MEDIUM", "HIGH"), nullable=False)
    is_self    = Column(Boolean, default=True, nullable=False)  # ← THÊM

    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="predictions")
    

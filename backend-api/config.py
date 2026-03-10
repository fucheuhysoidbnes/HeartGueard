# -*- coding: utf-8 -*-
"""
Cấu hình ứng dụng — đọc từ file .env
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # === Database ===
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = "123456"
    DB_NAME: str = "heart_guard_db"

    @property
    def DATABASE_URL(self) -> str:
        return f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    # === JWT ===
    JWT_SECRET_KEY: str = "CHANGE_THIS_TO_A_LONG_RANDOM_SECRET"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 1 ngày

    # === Email (Gmail SMTP) ===
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = "dangthutrang2004thptahhnd@gmail.com"
    SMTP_PASSWORD: str = "lsqbrvmnewzbrjyq"  # Dùng App Password của Google

    # === Model ===
    MODEL_PATH: str = "../models/heart_mlp_pipeline.joblib"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()

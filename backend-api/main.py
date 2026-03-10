# -*- coding: utf-8 -*-
"""
HeartGuard - FastAPI Backend
Chạy: uvicorn main:app --reload --port 8000
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import auth, predict, history

app = FastAPI(
    title="HeartGuard API",
    description="Backend API cho ứng dụng dự đoán nguy cơ bệnh tim HeartGuard",
    version="1.0.0",
)

# Cho phép React Native gọi API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Đổi thành domain cụ thể khi deploy
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Đăng ký các router
app.include_router(auth.router,    prefix="/api/auth",    tags=["Auth"])
app.include_router(predict.router, prefix="/api/predict", tags=["Predict"])
app.include_router(history.router, prefix="/api/history", tags=["History"])


@app.get("/")
def health_check():
    return {"status": "ok", "message": "HeartGuard API đang chạy!"}

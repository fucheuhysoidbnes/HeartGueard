# -*- coding: utf-8 -*-
"""
Router: Lịch sử dự đoán & dữ liệu biểu đồ xu hướng
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from database import get_db
from models import Prediction
from schemas import HistoryResponse, PredictionItem, TrendResponse, TrendPoint
from utils import get_current_user_id

router = APIRouter()


# ─────────────────────────────────────────────
# GET /api/history
# Lấy danh sách lần dự đoán của user hiện tại
# ─────────────────────────────────────────────
@router.get("", response_model=HistoryResponse)
def get_history(
    page:    int = Query(1, ge=1),
    limit:   int = Query(10, ge=1, le=50),
    db:      Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    offset = (page - 1) * limit

    total = db.query(func.count(Prediction.predict_id))\
              .filter(Prediction.user_id == user_id)\
              .scalar()

    records = (
        db.query(Prediction)
        .filter(Prediction.user_id == user_id)
        .order_by(Prediction.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return HistoryResponse(
        total   = total,
        records = [PredictionItem.model_validate(r) for r in records],
    )


# ─────────────────────────────────────────────
# GET /api/history/trend
# Dữ liệu cho màn hình biểu đồ xu hướng (Line Chart)
# Trục X = Ngày, Trục Y = risk_score (%)
# ─────────────────────────────────────────────
@router.get("/trend", response_model=TrendResponse)
def get_trend(
    db:      Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    rows = (
        db.query(
            func.date(Prediction.created_at).label("measure_date"),
            func.avg(Prediction.risk_score).label("avg_risk"),
        )
        .filter(Prediction.user_id == user_id)
        .group_by(func.date(Prediction.created_at))
        .order_by("measure_date")
        .all()
    )

    points = [
        TrendPoint(
            date       = str(row.measure_date),
            risk_score = round(float(row.avg_risk), 2),
        )
        for row in rows
    ]

    return TrendResponse(points=points)

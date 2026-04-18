# -*- coding: utf-8 -*-
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from database import get_db
from models import Prediction
from schemas import (
    HistoryResponse, PredictionItem,
    TrendResponse, TrendPoint,
    PredictionDetail, WarningItem,
)
from utils import get_current_user_id

router = APIRouter()


# ── Tái sử dụng logic từ predict.py ──────────────────────
def _build_warnings_and_recs(data: dict) -> tuple[list[WarningItem], list[str]]:
    warnings: list[WarningItem] = []
    recs: list[str] = []

    if data.get("chol", 0) > 240:
        warnings.append(WarningItem(
            field="chol",
            message=f"Cholesterol cao ({data['chol']} mg/dl, ngưỡng bình thường < 200 mg/dl)",
            value=data["chol"]
        ))
        recs.append("Giảm thực phẩm nhiều chất béo bão hòa (đồ chiên, thịt đỏ, đồ hộp)")

    if data.get("trestbps", 0) > 140:
        warnings.append(WarningItem(
            field="trestbps",
            message=f"Huyết áp cao ({data['trestbps']} mmHg, ngưỡng bình thường < 120 mmHg)",
            value=data["trestbps"]
        ))
        recs.append("Hạn chế muối, tránh căng thẳng, đo huyết áp định kỳ")

    if data.get("thalach", 0) > 180:
        warnings.append(WarningItem(
            field="thalach",
            message=f"Nhịp tim tối đa rất cao ({data['thalach']} bpm)",
            value=data["thalach"]
        ))
        recs.append("Tham khảo bác sĩ trước khi tập thể dục cường độ cao")

    if data.get("fbs", 0) == 1:
        warnings.append(WarningItem(
            field="fbs",
            message="Đường huyết lúc đói > 120 mg/dl — nguy cơ tiểu đường",
            value=data["fbs"]
        ))
        recs.append("Kiểm soát đường huyết, hạn chế đồ ngọt và tinh bột tinh chế")

    if data.get("exang", 0) == 1:
        warnings.append(WarningItem(
            field="exang",
            message="Có đau thắt ngực khi vận động — dấu hiệu thiếu máu cơ tim",
            value=data["exang"]
        ))
        recs.append("Ngừng các hoạt động gắng sức, gặp bác sĩ chuyên khoa Tim mạch sớm")

    if data.get("oldpeak", 0) > 2.0:
        warnings.append(WarningItem(
            field="oldpeak",
            message=f"ST depression bất thường ({data['oldpeak']})",
            value=data["oldpeak"]
        ))
        recs.append("Cần chụp mạch vành để đánh giá chính xác tình trạng tim")

    recs.append("Tập thể dục vừa phải ít nhất 30 phút mỗi ngày (đi bộ, đạp xe, bơi lội)")
    recs.append("Khám sức khỏe tim mạch định kỳ 6 tháng/lần")

    return warnings, recs


# ─── 1. GET /api/history ─────────────────────────────────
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


# ─── 2. GET /api/history/trend ───────────────────────────
# PHẢI đặt TRƯỚC /{predict_id} để tránh bị match nhầm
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


# ─── 3. GET /api/history/{predict_id} ────────────────────
# PHẢI đặt SAU /trend
@router.get("/{predict_id}", response_model=PredictionDetail)
def get_history_detail(
    predict_id: int,
    db:         Session = Depends(get_db),
    user_id:    int = Depends(get_current_user_id),
):
    record = (
        db.query(Prediction)
        .filter(
            Prediction.predict_id == predict_id,
            Prediction.user_id    == user_id,
        )
        .first()
    )
    if not record:
        raise HTTPException(status_code=404, detail="Không tìm thấy bản ghi")

    input_data = {
        "age":      record.age,
        "sex":      record.sex,
        "cp":       record.cp,
        "trestbps": record.trestbps,
        "chol":     record.chol,
        "fbs":      record.fbs,
        "restecg":  record.restecg,
        "thalach":  record.thalach,
        "exang":    record.exang,
        "oldpeak":  record.oldpeak,
        "slope":    record.slope,
        "ca":       record.ca,
        "thal":     record.thal,
    }
    warnings, recs = _build_warnings_and_recs(input_data)

    return PredictionDetail(
        predict_id      = record.predict_id,
        age             = record.age,
        sex             = record.sex,
        cp              = record.cp,
        trestbps        = record.trestbps,
        chol            = record.chol,
        fbs             = record.fbs,
        restecg         = record.restecg,
        thalach         = record.thalach,
        exang           = record.exang,
        oldpeak         = record.oldpeak,
        slope           = record.slope,
        ca              = record.ca,
        thal            = record.thal,
        risk_score      = record.risk_score,
        risk_label      = record.risk_label,
        is_self         = getattr(record, "is_self", True),
        warnings        = warnings,
        recommendations = recs,
        created_at      = record.created_at,
    )
# ─── DELETE /api/history/{predict_id} ────────────────────
@router.delete("/{predict_id}")
def delete_history(
    predict_id: int,
    db:         Session = Depends(get_db),
    user_id:    int = Depends(get_current_user_id),
):
    record = (
        db.query(Prediction)
        .filter(
            Prediction.predict_id == predict_id,
            Prediction.user_id    == user_id,
        )
        .first()
    )
    if not record:
        raise HTTPException(status_code=404, detail="Không tìm thấy bản ghi")

    db.delete(record)
    db.commit()
    return {"message": "Đã xóa thành công"}
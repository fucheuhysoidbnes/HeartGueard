# -*- coding: utf-8 -*-
"""
Router: Dự đoán nguy cơ bệnh tim
Tích hợp trực tiếp HeartDiseasePredictor từ predict_service.py gốc
"""

import sys
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import User, Prediction
from schemas import PredictRequest, PredictResponse, WarningItem
from utils import get_current_user_id
from config import settings

# ── Import HeartDiseasePredictor từ code gốc của model ──────────────────────
# Thêm thư mục src của project MLP vào sys.path
from predict_service import HeartDiseasePredictor

predictor = HeartDiseasePredictor(model_path=Path(settings.MODEL_PATH).resolve())
# ─────────────────────────────────────────────────────────────────────────────

router = APIRouter()


def _build_warnings_and_recs(data: dict) -> tuple[list[WarningItem], list[str]]:
    """
    Phân tích các chỉ số bất thường và tạo cảnh báo + khuyến nghị y tế.
    """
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

    # Khuyến nghị chung luôn có
    recs.append("Tập thể dục vừa phải ít nhất 30 phút mỗi ngày (đi bộ, đạp xe, bơi lội)")
    recs.append("Khám sức khỏe tim mạch định kỳ 6 tháng/lần")

    return warnings, recs


def _score_to_label(score: float) -> str:
    if score < 40:
        return "LOW"
    elif score < 70:
        return "MEDIUM"
    return "HIGH"


# ─────────────────────────────────────────────
# POST /api/predict
# ─────────────────────────────────────────────
@router.post("", response_model=PredictResponse)
def predict(
    req: PredictRequest,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Không tìm thấy người dùng")

    # Khi is_self=True: lấy age & sex từ profile người dùng
    if req.is_self:
        if user.age is None or user.sex is None:
            raise HTTPException(
                status_code=400,
                detail="Tài khoản chưa cập nhật tuổi và giới tính. "
                       "Vui lòng cập nhật hồ sơ hoặc bỏ chọn 'Kiểm tra cho bản thân'."
            )
        age = user.age
        sex = user.sex
    else:
        # is_self=False: người dùng tự nhập age & sex của người khác
        if req.age is None or req.sex is None:
            raise HTTPException(
                status_code=400,
                detail="Vui lòng nhập tuổi và giới tính của người được kiểm tra"
            )
        age = req.age
        sex = req.sex

    # Chuẩn bị dict input khớp với FEATURE_COLUMNS trong config.py gốc
    input_data = {
        "age":      age,
        "sex":      sex,
        "cp":       req.cp,
        "trestbps": req.trestbps,
        "chol":     req.chol,
        "fbs":      req.fbs,
        "restecg":  req.restecg,
        "thalach":  req.thalach,
        "exang":    req.exang,
        "oldpeak":  req.oldpeak,
        "slope":    req.slope,
        "ca":       req.ca,
        "thal":     req.thal,
    }

    # Chạy model MLP (dùng HeartDiseasePredictor.predict() từ code gốc)
    label, prob = predictor.predict(input_data)

    risk_score = round(prob * 100, 2)   # Chuyển sang %
    risk_label = _score_to_label(risk_score)

    # Tạo cảnh báo và khuyến nghị
    warnings, recs = _build_warnings_and_recs(input_data)

    # Chỉ lưu vào DB khi is_self = True
    saved = False
    if req.is_self:
        record = Prediction(
            user_id   = user_id,
            risk_score = risk_score,
            risk_label = risk_label,
            **input_data,
        )
        db.add(record)
        db.commit()
        saved = True

    return PredictResponse(
        risk_score      = risk_score,
        risk_label      = risk_label,
        label           = label,
        warnings        = warnings,
        recommendations = recs,
        saved           = saved,
    )

# -*- coding: utf-8 -*-
from typing import Dict, Tuple

import numpy as np
import joblib
import pandas as pd

from ml_config import MODEL_PATH, FEATURE_COLUMNS


class HeartDiseasePredictor:
    def __init__(self, model_path=MODEL_PATH):
        self.model_path = model_path
        self.model = self._load_model()

    def _load_model(self):
        try:
            model = joblib.load(self.model_path)
            return model
        except FileNotFoundError:
            raise FileNotFoundError(
                f"Không tìm thấy file mô hình tại {self.model_path}. "
                f"Hãy chạy train_model.py trước."
            )

    def predict(self, input_data: Dict[str, float]):
        """
        Trả về:
            label: 0/1
            prob_positive: xác suất bị bệnh
        """

        # CHUYỂN INPUT THÀNH DATAFRAME (bắt buộc cho ColumnTransformer)
        df = pd.DataFrame([input_data])   # <-- Dòng quan trọng

        # Dự đoán
        prob = self.model.predict_proba(df)[0, 1]
        label = int(prob >= 0.5)

        return label, float(prob)

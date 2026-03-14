import pickle
from pathlib import Path

import numpy as np
import pandas as pd

MODEL_PATH = Path(__file__).resolve().parent / "models" / "kidney_model.pkl"


def load_model():
    with open(MODEL_PATH, "rb") as file:
        return pickle.load(file)


def predict_ckd(data, model=None):
    if model is None:
        model = load_model()

    if hasattr(model, "feature_names_in_"):
        feature_names = list(model.feature_names_in_)
        if len(data) != len(feature_names):
            raise ValueError(
                f"Expected {len(feature_names)} features, got {len(data)}. "
                "Check the input order and length."
            )
        input_data = pd.DataFrame([data], columns=feature_names)
    else:
        input_data = np.array(data, dtype=float).reshape(1, -1)

    prediction = model.predict(input_data)

    if hasattr(model, "predict_proba"):
        probability = model.predict_proba(input_data)
        ckd_prob = probability[0][1]
    else:
        ckd_prob = float(prediction[0])

    if prediction[0] == 1:
        risk = "High Risk of Chronic Kidney Disease"
    else:
        risk = "Low Risk of Chronic Kidney Disease"

    return {
        "risk": risk,
        "probability": round(ckd_prob * 100, 2),
    }
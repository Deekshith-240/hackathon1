from __future__ import annotations

from dataclasses import dataclass
from typing import List, Dict, Tuple

import numpy as np

try:
    from transformers import AutoTokenizer, AutoModel
    import torch

    TRANSFORMERS_AVAILABLE = True
except Exception:
    TRANSFORMERS_AVAILABLE = False

try:
    from xgboost import XGBClassifier

    XGBOOST_AVAILABLE = True
except Exception:
    from sklearn.ensemble import GradientBoostingClassifier as XGBClassifier

    XGBOOST_AVAILABLE = False


BIOBERT_MODEL = "dmis-lab/biobert-base-cased-v1.1"
TRIAGE_LABELS = ["Routine", "Urgent", "Emergency"]

SYMPTOM_KEYWORDS = [
    "fever",
    "cough",
    "dry cough",
    "chest pain",
    "fatigue",
    "shortness of breath",
    "dizziness",
    "confusion",
    "vomiting",
    "headache",
    "sore throat",
    "body aches",
]


@dataclass
class Embedder:
    source: str
    dim: int

    def encode(self, text: str) -> np.ndarray:
        raise NotImplementedError


class KeywordEmbedder(Embedder):
    def __init__(self) -> None:
        super().__init__(source="keyword", dim=len(SYMPTOM_KEYWORDS))

    def encode(self, text: str) -> np.ndarray:
        lowered = text.lower()
        return np.array(
            [lowered.count(k) for k in SYMPTOM_KEYWORDS],
            dtype=float,
        )


class BioBertEmbedder(Embedder):
    def __init__(self) -> None:
        if not TRANSFORMERS_AVAILABLE:
            raise RuntimeError("transformers/torch not available")
        super().__init__(source="biobert", dim=768)
        self.tokenizer = AutoTokenizer.from_pretrained(BIOBERT_MODEL)
        self.model = AutoModel.from_pretrained(BIOBERT_MODEL)

    def encode(self, text: str) -> np.ndarray:
        tokens = self.tokenizer(
            text,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=128,
        )
        with torch.no_grad():
            outputs = self.model(**tokens)
        hidden = outputs.last_hidden_state
        mask = tokens["attention_mask"].unsqueeze(-1)
        pooled = (hidden * mask).sum(dim=1) / mask.sum(dim=1).clamp(min=1)
        return pooled.squeeze(0).cpu().numpy()


def get_embedder() -> Embedder:
    if TRANSFORMERS_AVAILABLE:
        try:
            return BioBertEmbedder()
        except Exception:
            return KeywordEmbedder()
    return KeywordEmbedder()


def build_feature_vector(
    symptom_text: str,
    vitals: Dict[str, float],
    embedder: Embedder,
) -> np.ndarray:
    symptom_vec = embedder.encode(symptom_text)
    vitals_vec = np.array(
        [
            vitals["heart_rate"],
            vitals["blood_pressure"],
            vitals["oxygen_levels"],
            vitals["temperature"],
        ],
        dtype=float,
    )
    return np.concatenate([symptom_vec, vitals_vec], axis=0)


def train_demo_model(embedder: Embedder) -> Tuple[object, str]:
    # Demo-only samples for hackathon usage.
    samples = [
        (
            "fever dry cough chest pain fatigue",
            [110, 145, 90, 102.0],
            "Emergency",
        ),
        ("shortness of breath chest pain", [120, 150, 86, 101.0], "Emergency"),
        ("high fever confusion", [130, 145, 88, 104.0], "Emergency"),
        ("severe shortness of breath", [140, 160, 82, 103.0], "Emergency"),
        ("fatigue dizziness", [95, 130, 92, 100.0], "Urgent"),
        ("fever body aches", [100, 128, 94, 101.0], "Urgent"),
        ("abdominal pain vomiting", [110, 135, 92, 100.0], "Urgent"),
        ("chest tightness", [105, 138, 93, 99.0], "Urgent"),
        ("mild cough sore throat", [80, 120, 97, 99.0], "Routine"),
        ("headache nausea", [88, 125, 95, 99.0], "Routine"),
        ("runny nose sneezing", [75, 118, 98, 98.0], "Routine"),
        ("fatigue dry cough", [90, 124, 96, 100.0], "Routine"),
    ]

    X = []
    y = []
    for symptoms, vitals_list, label in samples:
        vitals = {
            "heart_rate": vitals_list[0],
            "blood_pressure": vitals_list[1],
            "oxygen_levels": vitals_list[2],
            "temperature": vitals_list[3],
        }
        X.append(build_feature_vector(symptoms, vitals, embedder))
        y.append(TRIAGE_LABELS.index(label))

    X = np.vstack(X)
    y = np.array(y)

    if XGBOOST_AVAILABLE:
        model = XGBClassifier(
            objective="multi:softprob",
            num_class=len(TRIAGE_LABELS),
            eval_metric="mlogloss",
            n_estimators=60,
            max_depth=3,
            learning_rate=0.2,
            subsample=0.9,
            colsample_bytree=0.9,
            random_state=42,
        )
        source = "xgboost"
    else:
        model = XGBClassifier(random_state=42)
        source = "sklearn-gb"

    model.fit(X, y)
    return model, source


def predict_triage(
    symptoms: List[str],
    vitals: Dict[str, float],
    embedder: Embedder,
    model: object,
) -> Dict[str, object]:
    symptom_text = " ".join(symptoms)
    features = build_feature_vector(
        symptom_text,
        vitals,
        embedder,
    ).reshape(1, -1)

    probs = model.predict_proba(features)[0]
    idx = int(np.argmax(probs))
    return {
        "triage": TRIAGE_LABELS[idx],
        "probabilities": {
            label: round(float(probs[i]) * 100, 2)
            for i, label in enumerate(TRIAGE_LABELS)
        },
    }

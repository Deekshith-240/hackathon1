import pickle
from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "kidney_disease.csv"
MODEL_PATH = BASE_DIR / "models" / "kidney_model.pkl"


def train_and_save_model(save_model=True, random_state=42):
    # Load dataset
    df = pd.read_csv(DATA_PATH)

    # Replace missing values
    df.replace("?", pd.NA, inplace=True)

    # Drop non-feature columns if present
    if "id" in df.columns:
        df = df.drop(columns=["id"])

    # Convert categorical columns
    label_encoder = LabelEncoder()
    for col in df.columns:
        if df[col].dtype == "object":
            df[col] = label_encoder.fit_transform(df[col].astype(str))

    # Fill missing values
    imputer = SimpleImputer(strategy="mean")
    df[:] = imputer.fit_transform(df)

    # Features and target
    X = df.drop("classification", axis=1)
    y = df["classification"]

    # Train test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=random_state
    )

    # Train model
    model = RandomForestClassifier(random_state=random_state)
    model.fit(X_train, y_train)

    # Evaluate
    pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, pred)

    if save_model:
        MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(MODEL_PATH, "wb") as file:
            pickle.dump(model, file)

    return model, accuracy


if __name__ == "__main__":
    model, accuracy = train_and_save_model()
    print("Model Accuracy:", round(accuracy * 100, 2), "%")
    print("Model saved successfully")
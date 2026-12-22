import json
from pathlib import Path

import joblib
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import (accuracy_score, f1_score, mean_absolute_error,
                             r2_score, root_mean_squared_error)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline

from src.preprocessing import (
    LEVEL_FEATURES, LEVEL_TARGET, LEVEL_NUM, LEVEL_CAT,
    CAL_FEATURES, CAL_TARGET, CAL_NUM, CAL_CAT, build_preprocessor,
)
from src.utils import load_data

MODELS_DIR = Path(__file__).resolve().parent.parent / "models"


def train_level_model(df):
    X, y = df[LEVEL_FEATURES], df[LEVEL_TARGET]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    pipe = Pipeline([
        ("prep", build_preprocessor(LEVEL_NUM, LEVEL_CAT)),
        ("model", LogisticRegression(max_iter=1000)),
    ])
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    search = GridSearchCV(pipe, {"model__C": [0.01, 0.1, 1, 10, 100]},
                          cv=cv, scoring="f1_macro", n_jobs=-1)
    search.fit(X_train, y_train)

    model = search.best_estimator_
    pred = model.predict(X_test)
    metrics = {
        "accuracy": round(float(accuracy_score(y_test, pred)), 3),
        "f1_macro": round(float(f1_score(y_test, pred, average="macro")), 3),
        "best_C": float(search.best_params_["model__C"]),
        "n_train": len(X_train),
        "n_test": len(X_test),
    }
    return model, metrics


def train_calories_model(df):
    X, y = df[CAL_FEATURES], df[CAL_TARGET]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    model = Pipeline([
        ("prep", build_preprocessor(CAL_NUM, CAL_CAT)),
        ("model", LinearRegression()),
    ])
    model.fit(X_train, y_train)

    pred = model.predict(X_test)
    metrics = {
        "mae": round(float(mean_absolute_error(y_test, pred)), 1),
        "rmse": round(float(root_mean_squared_error(y_test, pred)), 1),
        "r2": round(float(r2_score(y_test, pred)), 3),
        "n_train": len(X_train),
        "n_test": len(X_test),
    }
    return model, metrics


def main():
    df = load_data()
    MODELS_DIR.mkdir(exist_ok=True)

    model_a, metrics_a = train_level_model(df)
    model_b, metrics_b = train_calories_model(df)

    joblib.dump(model_a, MODELS_DIR / "level_model.joblib")
    joblib.dump(model_b, MODELS_DIR / "calories_model.joblib")
    with open(MODELS_DIR / "metrics.json", "w", encoding="utf-8") as f:
        json.dump({"level": metrics_a, "calories": metrics_b},
                  f, indent=2, ensure_ascii=False)

    print("Modèle A (niveau)   :", metrics_a)
    print("Modèle B (calories) :", metrics_b)
    print("Fichiers enregistrés dans", MODELS_DIR)


if __name__ == "__main__":
    main()
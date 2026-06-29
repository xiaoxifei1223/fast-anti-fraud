import argparse
import json
from pathlib import Path

import joblib
import lightgbm as lgb
import pandas as pd
from sklearn.model_selection import train_test_split


DEFAULT_FEATURES = ["Amount", "Time"] + [f"V{i}" for i in range(1, 29)]


def load_data(csv_path: Path) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    if "Class" not in df.columns:
        raise ValueError(f"Dataset {csv_path} must contain a 'Class' column")
    missing = [f for f in DEFAULT_FEATURES if f not in df.columns]
    if missing:
        raise ValueError(f"Missing features: {missing}")
    return df


def train_model(df: pd.DataFrame, features: list[str]) -> lgb.LGBMClassifier:
    X = df[features]
    y = df["Class"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    model = lgb.LGBMClassifier(
        objective="binary",
        boosting_type="gbdt",
        num_leaves=15,
        learning_rate=0.05,
        n_estimators=50,
        random_state=42,
        verbosity=-1,
    )
    model.fit(X_train, y_train)
    score = model.score(X_test, y_test)
    print(f"Model accuracy on test set: {score:.4f}")
    return model


def save_artifacts(
    model: lgb.LGBMClassifier,
    features: list[str],
    model_dir: Path,
) -> None:
    model_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_dir / "l1_lgbm.pkl")
    (model_dir / "features.json").write_text(
        json.dumps({"features": features}, indent=2)
    )
    print(f"Saved model and features to {model_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Train Layer 1 LightGBM model")
    parser.add_argument(
        "--data",
        type=Path,
        default=Path("../data/creditcard/creditcard.csv"),
        help="Path to creditcard.csv",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("models"),
        help="Output directory for model artifacts",
    )
    parser.add_argument(
        "--features",
        nargs="+",
        default=DEFAULT_FEATURES,
        help="Feature columns to use",
    )
    args = parser.parse_args()

    df = load_data(args.data)
    model = train_model(df, args.features)
    save_artifacts(model, args.features, args.out)


if __name__ == "__main__":
    main()

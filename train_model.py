"""Reproduce the previous holdout, then fit and save the deployment model."""

import argparse
import json
import pickle
from pathlib import Path

import pandas as pd
import sklearn
import xgboost
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier

from schema import FEATURES

BASE_DIR = Path(__file__).resolve().parent


def new_classifier():
    return XGBClassifier(
        n_estimators=100,
        max_depth=3,
        learning_rate=0.1,
        random_state=42,
        eval_metric="logloss",
        n_jobs=1,
    )


def main(data_path: Path, output_dir: Path):
    # This file is the headerless UCI CSV used in the previous module.
    raw = pd.read_csv(
        data_path, header=None, names=["SampleID", *FEATURES, "Class"], na_values=["?"]
    )
    complete = raw.drop(columns="SampleID").dropna().reset_index(drop=True)
    predictors = complete[list(FEATURES)]
    target = complete["Class"].map({2: 0, 4: 1})
    if target.isna().any() or set(target.unique()) != {0, 1}:
        raise ValueError("Expected both original UCI class labels, 2 and 4.")
    if not ((predictors >= 1) & (predictors <= 10) & (predictors % 1 == 0)).all().all():
        raise ValueError("Expected integer feature values from 1 to 10.")
    predictors = predictors.astype(int)
    target = target.astype(int)

    x_train, x_test, y_train, y_test = train_test_split(
        predictors, target, test_size=0.25, random_state=42, stratify=target
    )
    holdout_model = new_classifier().fit(x_train, y_train)
    predictions = holdout_model.predict(x_test)
    metrics = {
        "algorithm": "XGBoost",
        "raw_rows": len(raw),
        "complete_rows": len(complete),
        "holdout_training_rows": len(x_train),
        "holdout_test_rows": len(x_test),
        "holdout_accuracy": accuracy_score(y_test, predictions),
        "holdout_confusion_matrix_labels": ["Benign", "Malignant"],
        "holdout_confusion_matrix": confusion_matrix(y_test, predictions, labels=[0, 1]).tolist(),
        "deployment_training_rows": len(complete),
        "xgboost_version": xgboost.__version__,
        "scikit_learn_version": sklearn.__version__,
    }

    # Refit on all complete observations for the model that Flask will load.
    deployment_model = new_classifier().fit(predictors, target)
    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / "breast_cancer_model.pkl").open("wb") as file:
        pickle.dump(deployment_model, file, protocol=pickle.HIGHEST_PROTOCOL)
    summary = json.dumps(metrics, indent=2) + "\n"
    (output_dir / "metrics.json").write_text(summary, encoding="utf-8")
    print(summary, end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=BASE_DIR / "data" / "Breast_Cancer_Data.csv")
    parser.add_argument("--output-dir", type=Path, default=BASE_DIR / "models")
    args = parser.parse_args()
    main(args.data, args.output_dir)

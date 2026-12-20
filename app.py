"""Flask interface for the ANA680 XGBoost deployment exercise."""

import pickle
from pathlib import Path

import pandas as pd
from flask import Flask, render_template, request

from schema import CLASS_LABELS, FEATURES

MODEL_PATH = Path(__file__).resolve().parent / "models" / "breast_cancer_model.pkl"

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 4096

# Load the trusted model artifact created by train_model.py once per worker.
with MODEL_PATH.open("rb") as model_file:
    model = pickle.load(model_file)

if list(model.feature_names_in_) != list(FEATURES):
    raise RuntimeError("The model feature schema differs from the application schema.")


@app.get("/")
def index():
    return render_template("index.html", features=FEATURES, values={}, errors={})


@app.post("/predict")
def predict():
    values = {name: request.form.get(name, "").strip() for name in FEATURES}
    errors = {}
    row = {}
    for name in FEATURES:
        value = values[name]
        if value not in {str(score) for score in range(1, 11)}:
            errors[name] = "Enter a whole number from 1 to 10."
        else:
            row[name] = int(value)

    if errors:
        return render_template("index.html", features=FEATURES, values=values, errors=errors), 400

    observation = pd.DataFrame([row], columns=list(FEATURES))
    label = int(model.predict(observation)[0])
    return render_template(
        "index.html", features=FEATURES, values=values, errors={},
        prediction=CLASS_LABELS[label],
    )


@app.get("/health")
def health():
    return {"status": "ok"}

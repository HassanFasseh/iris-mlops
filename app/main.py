from functools import lru_cache

import joblib
from fastapi import FastAPI
from prometheus_client import Counter
from prometheus_fastapi_instrumentator import (
    Instrumentator,
)
from pydantic import BaseModel

app = FastAPI(title="Iris MLOps API")

Instrumentator().instrument(app).expose(app)

PREDICTIONS = Counter(
    "iris_predictions_total",
    "Number of Iris predictions",
    ["classe"],
)


class IrisInput(BaseModel):
    sepal_length: float
    sepal_width: float
    petal_length: float
    petal_width: float


def describe_measurements(data: IrisInput) -> dict:
    # Experience 4 : fonction non couverte par les tests (Quality Gate)
    values = [
        data.sepal_length,
        data.sepal_width,
        data.petal_length,
        data.petal_width,
    ]
    total = sum(values)
    mean = total / len(values)
    minimum = min(values)
    maximum = max(values)
    spread = maximum - minimum
    petal_ratio = data.petal_length / data.petal_width
    sepal_ratio = data.sepal_length / data.sepal_width
    return {
        "mean": mean,
        "spread": spread,
        "petal_ratio": petal_ratio,
        "sepal_ratio": sepal_ratio,
    }


def size_category(data: IrisInput) -> str:
    # Experience 4 : SonarQube ignore la couverture si moins de 20 nouvelles lignes
    petal_area = data.petal_length * data.petal_width
    sepal_area = data.sepal_length * data.sepal_width
    total_area = petal_area + sepal_area
    if total_area < 10:
        category = "small"
    elif total_area < 20:
        category = "medium"
    elif total_area < 30:
        category = "large"
    else:
        category = "very large"
    ratio = petal_area / sepal_area
    if ratio > 0.5:
        category = category + " (long petals)"
    elif ratio < 0.1:
        category = category + " (short petals)"
    label = category.upper()
    return label


@lru_cache
def get_model():
    return joblib.load("model.joblib")


@app.get("/")
def home():
    return {"message": "Iris API"}


@app.get("/health")
def health():
    get_model()
    return {"status": "UP"}


@app.post("/predict")
def predict(data: IrisInput):

    model = get_model()

    features = [
        [
            data.sepal_length,
            data.sepal_width,
            data.petal_length,
            data.petal_width,
        ]
    ]

    prediction = int(model.predict(features)[0])

    PREDICTIONS.labels(classe=str(prediction)).inc()

    return {"prediction": prediction}

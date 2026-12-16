import unittest
from unittest.mock import patch

import joblib
from fastapi.testclient import TestClient
from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression

from app.main import app, get_model

client = TestClient(app)

DATA = {
    "sepal_length": 5.1,
    "sepal_width": 3.5,
    "petal_length": 1.4,
    "petal_width": 0.2,
}


class TestAPI(unittest.TestCase):

    def test_home(self):
        self.assertEqual(client.get("/").status_code, 200)

    def test_health(self):
        with patch("app.main.get_model"):
            response = client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "UP")

    def test_prediction(self):
        with patch("app.main.get_model") as model:
            model.return_value.predict.return_value = [0]
            response = client.post("/predict", json=DATA)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["prediction"], 0)

    def test_invalid_data(self):
        self.assertEqual(client.post("/predict", json={}).status_code, 422)

    def test_metrics(self):
        self.assertEqual(client.get("/metrics").status_code, 200)


def test_real_model_loading(tmp_path, monkeypatch):
    X, y = load_iris(return_X_y=True)
    model = LogisticRegression(max_iter=1000).fit(X, y)

    joblib.dump(model, tmp_path / "model.joblib")
    monkeypatch.chdir(tmp_path)

    get_model.cache_clear()
    try:
        assert get_model() is not None
    finally:
        get_model.cache_clear()

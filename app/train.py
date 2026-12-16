import argparse

import joblib
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split


def train(track=True, threshold=0.90):
    X, y = load_iris(return_X_y=True)
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    if track:
        import mlflow
        import mlflow.sklearn

        mlflow.set_tracking_uri("sqlite:///mlflow.db")
        mlflow.set_experiment("Iris-MLOps")
    models = {
        "LogisticRegression": LogisticRegression(max_iter=1000),
        "RandomForest": RandomForestClassifier(n_estimators=100, random_state=42),
    }
    best = (-1, None, None)
    print(f"Train: {len(X_train)} | Validation: {len(X_val)}")
    for name, model in models.items():
        model.fit(X_train, y_train)
        predictions = model.predict(X_val)
        accuracy = accuracy_score(y_val, predictions)
        f1 = f1_score(y_val, predictions, average="macro")
        print(f"{name}: accuracy={accuracy:.6f}, f1_macro={f1:.6f}")
        if track:
            with mlflow.start_run(run_name=name):
                mlflow.log_param("model_type", name)
                mlflow.log_params(model.get_params())
                mlflow.log_metric("accuracy", accuracy)
                mlflow.log_metric("f1_macro", f1)
                mlflow.sklearn.log_model(
                    model,
                    name="model",
                    serialization_format="skops",
                    skops_trusted_types=["sklearn.tree._tree.Tree"],
                )
        if f1 > best[0]:
            best = (f1, name, model)
    print(f"Best model: {best[1]} | F1-score: {best[0]:.6f}")
    if best[0] < threshold:
        raise ValueError("Model validation failed")
    joblib.dump(best[2], "model.joblib")
    print("Artifact: model.joblib")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-mlflow", action="store_true")
    parser.add_argument("--threshold", type=float, default=0.90)
    args = parser.parse_args()
    train(not args.no_mlflow, args.threshold)

# Iris MLOps

Projet du TP intégrateur (Python 3.11 recommandé). Depuis la racine :
```sh
python -m venv .venv
# Windows : .venv\Scripts\activate
# Linux : source .venv/bin/activate
pip install -r requirements-dev.txt
ruff check . --fix
black .
python -m pytest -v --cov=app.main --cov-report=xml
python -m app.train
mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5000
# Autre terminal :
uvicorn app.main:app --port 8000
jmeter -n -t performance/test.jmx -l results.jtl -e -o jmeter-report
python performance/check_results.py
```
Mode local limité sans MLflow ni instrumentateur : python -m app.train --no-mlflow ; python -m unittest discover -s tests -v ; python performance/local_load.py ; python performance/check_results.py local-results.jtl.
Le mode local ne remplace pas JMeter ni Prometheus. Configurer SonarQube, les secrets GitHub et Azure OIDC (voir compte rendu) avant le push. Remplacer le domaine Azure dans monitoring/prometheus.yml, puis docker compose up -d depuis monitoring. Les alertes sont définies dans Prometheus ; les consulter dans /alerts. Le dashboard Grafana est provisionné automatiquement. Les services distants et le workflow ne sont pas testés dans cet environnement.

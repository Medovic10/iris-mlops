import csv
import time
from concurrent.futures import ThreadPoolExecutor

import httpx

DATA = {
    "sepal_length": 5.1,
    "sepal_width": 3.5,
    "petal_length": 1.4,
    "petal_width": 0.2,
}


def worker(index):
    time.sleep(index * 0.25)
    rows = []
    with httpx.Client(
        base_url="http://127.0.0.1:8000", timeout=10, trust_env=False
    ) as client:
        for _ in range(10):
            start = time.perf_counter()
            try:
                response = client.post("/predict", json=DATA)
                success = response.status_code == 200
            except httpx.HTTPError:
                success = False
            elapsed = round((time.perf_counter() - start) * 1000)
            rows.append({"elapsed": elapsed, "success": str(success).lower()})
    return rows


with ThreadPoolExecutor(max_workers=20) as pool:
    results = list(pool.map(worker, range(20)))
with open("local-results.jtl", "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=["elapsed", "success"])
    writer.writeheader()
    writer.writerows(row for group in results for row in group)

import os
import requests

API_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:5001"
).rstrip("/")


def api_get(endpoint, params=None):
    response = requests.get(
        f"{API_URL}{endpoint}",
        params=params,
        timeout=60
    )

    response.raise_for_status()
    return response.json()
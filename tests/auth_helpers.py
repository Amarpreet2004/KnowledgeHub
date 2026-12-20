"""Create real local demo sessions for API tests."""

from fastapi.testclient import TestClient

from knowledgehub.api.main import app
from knowledgehub.core.local_auth import COOKIE_NAME


def demo_session_headers(role):
    credentials = {
        "officer": "Officer123!",
        "reviewer": "Reviewer123!",
    }
    with TestClient(app) as client:
        response = client.post("/auth/login", json={"username": role, "password": credentials[role]})
        response.raise_for_status()
        return {"Cookie": f"{COOKIE_NAME}={client.cookies.get(COOKIE_NAME)}"}

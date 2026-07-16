import os
os.environ.setdefault("SPSTN_SECRET_KEY", "test")
from fastapi.testclient import TestClient
from app.main import app


def test_internal_local_email_is_accepted():
    with TestClient(app) as client:
        response = client.post(
            "/api/auth/login",
            json={"email": " ADMIN@SPSTN.LOCAL ", "password": "Admin123!"},
        )
        assert response.status_code == 200, response.text
        assert response.json()["user"]["email"] == "admin@spstn.local"


def test_malformed_email_is_rejected():
    with TestClient(app) as client:
        response = client.post(
            "/api/auth/login",
            json={"email": "adresse-invalide", "password": "Admin123!"},
        )
        assert response.status_code == 422

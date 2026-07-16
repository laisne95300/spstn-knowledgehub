import os
os.environ.setdefault("SPSTN_SECRET_KEY","test")
from uuid import uuid4
from fastapi.testclient import TestClient
from app.main import app

def test_health():
    with TestClient(app) as c:
        assert c.get('/api/health').status_code==200

def test_login_and_documents():
    with TestClient(app) as c:
        r=c.post('/api/auth/login',json={'email':'admin@spstn.local','password':'Admin123!'})
        assert r.status_code==200
        token=r.json()['access_token']
        assert c.get('/api/documents',headers={'Authorization':f'Bearer {token}'}).status_code==200

def test_upload_txt_and_chat():
    from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app


def test_upload_txt_and_chat():
    unique_id = uuid4().hex

    filename = f"procedure-{unique_id}.txt"
    content = (
        f"La procédure accident du travail {unique_id} "
        "impose une déclaration immédiate."
    ).encode("utf-8")

    with TestClient(app) as client:
        login_response = client.post(
            "/api/auth/login",
            json={
                "email": "admin@spstn.local",
                "password": "Admin123!",
            },
        )

        assert login_response.status_code == 200
        token = login_response.json()["access_token"]

        headers = {
            "Authorization": f"Bearer {token}",
        }

        upload_response = client.post(
            "/api/documents",
            headers=headers,
            files={
                "file": (
                    filename,
                    content,
                    "text/plain",
                )
            },
            data={
                "source": "test",
                "access_level": "personnel",
            },
        )

        assert upload_response.status_code == 200
        assert upload_response.json()["status"] == "indexed"

        chat_response = client.post(
            "/api/chat",
            headers=headers,
            json={
                "question": unique_id,
            },
        )

        assert chat_response.status_code == 200

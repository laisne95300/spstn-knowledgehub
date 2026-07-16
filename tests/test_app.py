import os
os.environ.setdefault("SPSTN_SECRET_KEY","test")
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
    with TestClient(app) as c:
        token=c.post('/api/auth/login',json={'email':'admin@spstn.local','password':'Admin123!'}).json()['access_token']
        h={'Authorization':f'Bearer {token}'}
        r=c.post('/api/documents',headers=h,files={'file':('procedure.txt',b'La procedure accident du travail impose une declaration immediate.','text/plain')},data={'source':'test','access_level':'personnel'})
        assert r.status_code==200 and r.json()['status']=='indexed'
        r=c.post('/api/chat',headers={**h,'Content-Type':'application/json'},json={'question':'Quelle procedure accident travail ?'})
        assert r.status_code==200 and r.json()['citations']

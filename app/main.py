from __future__ import annotations
import mimetypes, shutil, uuid
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import or_, select
from sqlalchemy.orm import Session
from .config import APP_NAME, DOCUMENT_DIR, MAX_UPLOAD_MB
from .db import Audit, Base, Chunk, Document, SessionLocal, User, engine
from .security import create_token, decode_token, hash_password, verify_password
from .services.extraction import chunk_pages, extract

ROLE_RANK={"personnel":1,"manager":2,"admin":3}

def get_db():
    db=SessionLocal()
    try: yield db
    finally: db.close()

def current_user(authorization:str|None=Header(default=None), db:Session=Depends(get_db)):
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(401,"Authentification requise")
    payload=decode_token(authorization.split(" ",1)[1])
    user=db.scalar(select(User).where(User.email==payload["sub"],User.active.is_(True)))
    if not user: raise HTTPException(401,"Utilisateur introuvable")
    return user

def audit(db,user,action,details=""):
    db.add(Audit(user_email=user.email,action=action,details=details)); db.commit()

def init_db():
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        if not db.scalar(select(User).where(User.email=="admin@spstn.local")):
            db.add_all([
                User(email="admin@spstn.local",full_name="Administrateur SPSTN",password_hash=hash_password("Admin123!"),role="admin"),
                User(email="manager@spstn.local",full_name="Manager SPSTN",password_hash=hash_password("Manager123!"),role="manager"),
                User(email="personnel@spstn.local",full_name="Personnel SPSTN",password_hash=hash_password("Personnel123!"),role="personnel")])
            db.commit()

@asynccontextmanager
async def lifespan(app:FastAPI):
    init_db(); yield

app=FastAPI(title=APP_NAME,lifespan=lifespan)
STATIC=Path(__file__).parent/"static"
app.mount("/static",StaticFiles(directory=STATIC),name="static")

class Login(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=8, max_length=256)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        email = value.strip().lower()
        if "@" not in email or email.startswith("@") or email.endswith("@"):
            raise ValueError("Adresse électronique invalide")
        return email
class Chat(BaseModel):
    question:str=Field(min_length=2,max_length=2000)

@app.get("/")
def home(): return FileResponse(STATIC/"index.html")
@app.get("/api/health")
def health(): return {"status":"ok","app":APP_NAME}
@app.post("/api/auth/login")
def login(data:Login,db:Session=Depends(get_db)):
    user=db.scalar(select(User).where(User.email==data.email,User.active.is_(True)))
    if not user or not verify_password(data.password,user.password_hash): raise HTTPException(401,"Identifiants incorrects")
    audit(db,user,"login")
    return {"access_token":create_token(user.email,user.role),"user":{"email":user.email,"full_name":user.full_name,"role":user.role}}
@app.get("/api/me")
def me(user:User=Depends(current_user)): return {"email":user.email,"full_name":user.full_name,"role":user.role}
@app.get("/api/documents")
def documents(user:User=Depends(current_user),db:Session=Depends(get_db)):
    allowed=[r for r,n in ROLE_RANK.items() if n<=ROLE_RANK[user.role]]
    docs=db.scalars(select(Document).where(Document.access_level.in_(allowed)).order_by(Document.created_at.desc())).all()
    return [{"id":d.id,"filename":d.filename,"source":d.source,"access_level":d.access_level,"status":d.status,"method":d.extraction_method,"created_at":d.created_at.isoformat()} for d in docs]
@app.post("/api/documents")
def upload(file:UploadFile=File(...),source:str=Form("import"),access_level:str=Form("personnel"),user:User=Depends(current_user),db:Session=Depends(get_db)):
    if ROLE_RANK.get(access_level,99)>ROLE_RANK[user.role]: raise HTTPException(403,"Niveau d'accès interdit")
    suffix=Path(file.filename or "document").suffix.lower(); stored=f"{uuid.uuid4().hex}{suffix}"; target=DOCUMENT_DIR/stored
    size=0
    with target.open("wb") as out:
        while chunk:=file.file.read(1024*1024):
            size+=len(chunk)
            if size>MAX_UPLOAD_MB*1024*1024:
                out.close(); target.unlink(missing_ok=True); raise HTTPException(413,"Fichier trop volumineux")
            out.write(chunk)
    doc=Document(filename=file.filename or stored,stored_name=stored,source=source,access_level=access_level,mime_type=file.content_type or mimetypes.guess_type(target.name)[0] or "application/octet-stream",status="processing")
    db.add(doc); db.commit(); db.refresh(doc)
    try:
        pages,method=extract(target); chunks=chunk_pages(pages)
        if not chunks: raise ValueError("Aucun texte exploitable extrait")
        db.add_all([Chunk(document_id=doc.id,page=p,position=pos,content=text) for p,pos,text in chunks])
        doc.status="indexed"; doc.extraction_method=method
    except Exception as exc:
        doc.status="error"; doc.error=str(exc)
    db.commit(); audit(db,user,"document.upload",doc.filename)
    return {"id":doc.id,"filename":doc.filename,"status":doc.status,"method":doc.extraction_method,"error":doc.error}
@app.post("/api/chat")
def chat(data:Chat,user:User=Depends(current_user),db:Session=Depends(get_db)):
    terms=[t.lower() for t in data.question.split() if len(t)>2][:10]
    allowed=[r for r,n in ROLE_RANK.items() if n<=ROLE_RANK[user.role]]
    stmt=select(Chunk,Document).join(Document,Chunk.document_id==Document.id).where(Document.access_level.in_(allowed),Document.status=="indexed")
    if terms: stmt=stmt.where(or_(*[Chunk.content.ilike(f"%{t}%") for t in terms]))
    rows=db.execute(stmt.limit(8)).all()
    if not rows:
        answer="Je n’ai trouvé aucun passage suffisamment pertinent dans les documents auxquels vous avez accès."
        citations=[]
    else:
        citations=[]; excerpts=[]
        for chunk,doc in rows:
            excerpt=chunk.content[:500].strip(); excerpts.append(excerpt)
            citations.append({"document_id":doc.id,"filename":doc.filename,"page":chunk.page,"excerpt":excerpt})
        answer="Voici les éléments retrouvés dans la base documentaire :\n\n"+"\n\n".join(f"• {e}" for e in excerpts[:4])
    audit(db,user,"chat",data.question[:300])
    return {"answer":answer,"citations":citations}

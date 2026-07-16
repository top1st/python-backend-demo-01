from fastapi import FastAPI, Depends, HTTPException, Header, status, Query
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String, JSON, DateTime
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

API_KEY = os.getenv("API_KEY") 

Base = declarative_base()

# Database Setup
DATABASE_URL = "sqlite:///./notes.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# SQLAlchemy Model
class NoteDB(Base):
    __tablename__ = "notes"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    body = Column(String, index=True)
    tags = Column(JSON, index=True, default=list)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now)

# Pydantic Models (validation and serialization)
class NoteBase(BaseModel):
    title: str
    body: str
    tags: list[str] = []

class NoteCreate(NoteBase):
    pass

class NoteUpdate(BaseModel):
    title: Optional[str] = None
    body: Optional[str] = None
    tags: Optional[list[str]] = None

class NoteResponse(NoteBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True 
        from_attributes = True

# Authentication Dependency
def verify_api_key(api_key: Optional[str] = Header(None, alias="X-API-Key")):
    if api_key is None:
        raise HTTPException(status_code=401, detail="API key is required")
    if api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return api_key

# Database Session Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# FastAPI App
app = FastAPI()

# Create tables if not exists
Base.metadata.create_all(bind=engine)

# Ping Endpoint
@app.get("/ping")
def ping():
    return {"status": "ok"}

# Secure Endpoint
@app.get("/secure")
def secure_endpoint(_: str = Depends(verify_api_key)):
    return {"message": "You have access!"}

# Create Note Endpoint
@app.post("/notes", response_model=NoteResponse, status_code=201)
def create_note(
    note: NoteCreate,
    db: Session = Depends(get_db),
    _: str = Depends(verify_api_key)
):
    """Create a new note."""
    db_note = NoteDB(
        title=note.title,
        body=note.body,
        tags=note.tags,
    )
    db.add(db_note)
    db.commit()
    db.refresh(db_note)
    return db_note

# List Notes Endpoint
@app.get("/notes", response_model=List[NoteResponse])
def list_notes(
    keyword: Optional[str] = Query(None, min_length=1, description="Search in title or body (case-insensitive)"),
    tag: Optional[str] = Query(None, min_length=1, description="Filter by exact tag"),
    db: Session = Depends(get_db),
    _: str = Depends(verify_api_key)
):
    """
    Get all notes, optionally filtered by keyword (title/body) or tag.
    Filtering is done in Python for SQLite compatibility.
    """
    notes = db.query(NoteDB).all()

    # Filter by tag (exact match)
    if tag:
        notes = [n for n in notes if tag in (n.tags or [])]

    # Filter by keyword (case-insensitive)
    if keyword:
        keyword_lower = keyword.lower()
        notes = [
            n for n in notes
            if keyword_lower in n.title.lower() or keyword_lower in n.body.lower()
        ]

    return notes
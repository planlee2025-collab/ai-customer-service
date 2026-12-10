from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

DATABASE_URL = "sqlite:///./customer_service.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Inquiry(Base):
    __tablename__ = "inquiries"
    id = Column(Integer, primary_key=True, index=True)
    channel = Column(String(50))
    customer_name = Column(String(100))
    customer_email = Column(String(200))
    content = Column(Text)
    category = Column(String(100))
    summary = Column(Text)
    urgency = Column(String(20))
    assigned_dept = Column(String(100))
    status = Column(String(50), default="접수")
    ai_answer = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

class ProcessHistory(Base):
    __tablename__ = "process_histories"
    id = Column(Integer, primary_key=True, index=True)
    inquiry_id = Column(Integer)
    action = Column(String(200))
    handler = Column(String(100))
    note = Column(Text)
    created_at = Column(DateTime, default=datetime.now)

class KnowledgeBase(Base):
    __tablename__ = "knowledge_base"
    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(100))
    question = Column(Text)
    answer = Column(Text)
    source = Column(String(200))
    created_at = Column(DateTime, default=datetime.now)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    Base.metadata.create_all(bind=engine)

from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import Optional
from database import get_db, init_db, Inquiry, KnowledgeBase, ProcessHistory
from ai_service import analyze_inquiry
from seed_data import seed
from datetime import datetime
import os

app = FastAPI(title="AI 고객문의 관리 시스템")

os.makedirs("templates", exist_ok=True)
os.makedirs("static", exist_ok=True)

templates = Jinja2Templates(directory="templates")

@app.on_event("startup")
def startup():
    init_db()
    seed()

class InquiryCreate(BaseModel):
    channel: str
    customer_name: str
    customer_email: str
    content: str

class StatusUpdate(BaseModel):
    status: str
    handler: str
    note: Optional[str] = ""

@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api/inquiries")
def get_inquiries(status: Optional[str] = None, category: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(Inquiry)
    if status:
        q = q.filter(Inquiry.status == status)
    if category:
        q = q.filter(Inquiry.category == category)
    return q.order_by(Inquiry.created_at.desc()).all()

@app.post("/api/inquiries")
def create_inquiry(data: InquiryCreate, db: Session = Depends(get_db)):
    faq_list = db.query(KnowledgeBase).all()
    faq_context = "\n".join([f"Q: {f.question}\nA: {f.answer}" for f in faq_list[:5]])

    ai_result = analyze_inquiry(data.content, faq_context)

    inquiry = Inquiry(
        channel=data.channel,
        customer_name=data.customer_name,
        customer_email=data.customer_email,
        content=data.content,
        category=ai_result.get("category", "기타문의"),
        summary=ai_result.get("summary", ""),
        urgency=ai_result.get("urgency", "보통"),
        assigned_dept=ai_result.get("assigned_dept", "현장지원팀"),
        ai_answer=ai_result.get("ai_answer", ""),
        status="접수"
    )
    db.add(inquiry)
    db.commit()
    db.refresh(inquiry)

    history = ProcessHistory(inquiry_id=inquiry.id, action="문의 접수 및 AI 분석 완료", handler="AI시스템", note=f"유형: {inquiry.category}, 긴급도: {inquiry.urgency}")
    db.add(history)
    db.commit()
    return inquiry

@app.get("/api/inquiries/{id}")
def get_inquiry(id: int, db: Session = Depends(get_db)):
    inquiry = db.query(Inquiry).filter(Inquiry.id == id).first()
    if not inquiry:
        raise HTTPException(status_code=404, detail="문의를 찾을 수 없습니다")
    history = db.query(ProcessHistory).filter(ProcessHistory.inquiry_id == id).all()
    return {"inquiry": inquiry, "history": history}

@app.put("/api/inquiries/{id}/status")
def update_status(id: int, data: StatusUpdate, db: Session = Depends(get_db)):
    inquiry = db.query(Inquiry).filter(Inquiry.id == id).first()
    if not inquiry:
        raise HTTPException(status_code=404, detail="문의를 찾을 수 없습니다")
    inquiry.status = data.status
    inquiry.updated_at = datetime.now()

    history = ProcessHistory(inquiry_id=id, action=f"상태 변경: {data.status}", handler=data.handler, note=data.note)
    db.add(history)
    db.commit()

    if data.status == "완료":
        existing = db.query(KnowledgeBase).filter(KnowledgeBase.question == inquiry.summary).first()
        if not existing and inquiry.ai_answer:
            kb = KnowledgeBase(category=inquiry.category, question=inquiry.summary, answer=inquiry.ai_answer, source=f"문의#{id} 처리완료")
            db.add(kb)
            db.commit()

    return {"message": "상태가 업데이트 되었습니다"}

@app.get("/api/dashboard")
def get_dashboard(db: Session = Depends(get_db)):
    total = db.query(Inquiry).count()
    by_status = db.query(Inquiry.status, func.count(Inquiry.id)).group_by(Inquiry.status).all()
    by_category = db.query(Inquiry.category, func.count(Inquiry.id)).group_by(Inquiry.category).all()
    by_urgency = db.query(Inquiry.urgency, func.count(Inquiry.id)).group_by(Inquiry.urgency).all()
    by_channel = db.query(Inquiry.channel, func.count(Inquiry.id)).group_by(Inquiry.channel).all()
    return {
        "total": total,
        "by_status": [{"status": s, "count": c} for s, c in by_status],
        "by_category": [{"category": c, "count": n} for c, n in by_category],
        "by_urgency": [{"urgency": u, "count": c} for u, c in by_urgency],
        "by_channel": [{"channel": ch, "count": c} for ch, c in by_channel],
    }

@app.get("/api/knowledge")
def get_knowledge(db: Session = Depends(get_db)):
    return db.query(KnowledgeBase).order_by(KnowledgeBase.created_at.desc()).all()

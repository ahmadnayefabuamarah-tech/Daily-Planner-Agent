from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from . import models, schemas, crud
from .database import engine, get_db
from pydantic import BaseModel
from .agent import run_agent
# إنشاء الجداول تلقائياً عند تشغيل التطبيق
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Daily Planner AI Agent API",
    description="Backend لإدارة المهام اليومية مع وكيل ذكاء اصطناعي",
    version="1.0.0"
)

@app.post("/tasks/", response_model=schemas.TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(task: schemas.TaskCreate, db: Session = Depends(get_db)):
    return crud.create_task(db=db, task=task)

@app.get("/tasks/", response_model=List[schemas.TaskResponse])
def read_tasks(
    completed: Optional[bool] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    return crud.get_tasks(db, skip=skip, limit=limit, completed=completed)

@app.get("/tasks/{task_id}", response_model=schemas.TaskResponse)
def read_task(task_id: int, db: Session = Depends(get_db)):
    db_task = crud.get_task(db, task_id=task_id)
    if db_task is None:
        raise HTTPException(status_code=404, detail="المهمة غير موجودة")
    return db_task

@app.patch("/tasks/{task_id}", response_model=schemas.TaskResponse)
def update_task(task_id: int, task: schemas.TaskUpdate, db: Session = Depends(get_db)):
    db_task = crud.update_task(db, task_id=task_id, task_update=task)
    if db_task is None:
        raise HTTPException(status_code=404, detail="المهمة غير موجودة")
    return db_task

@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    success = crud.delete_task(db, task_id=task_id)
    if not success:
        raise HTTPException(status_code=404, detail="المهمة غير موجودة")
    return None

class ChatRequest(BaseModel):
    message: str
    thread_id: str = "default-session"
class ChatResponse(BaseModel):
    reply: str

@app.post("/agent/chat", response_model=ChatResponse, tags=["AI Agent"])
def chat_with_agent(request: ChatRequest):
    reply = run_agent(request.message, thread_id=request.thread_id)
    return ChatResponse(reply=reply)
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from utils.database import get_db
from utils.security import get_current_active_user
from models import MonitoringTask, User, MonitoringFrequency
from pydantic import BaseModel

router = APIRouter()

class MonitoringTaskBase(BaseModel):
    name: str
    frequency: MonitoringFrequency
    assigned_to_id: int

class MonitoringTaskCreate(MonitoringTaskBase):
    pass

class MonitoringTaskResponse(MonitoringTaskBase):
    id: int
    last_completed_date: Optional[datetime]

    class Config:
        from_attributes = True

@router.post("/monitoring-tasks", response_model=MonitoringTaskResponse)
async def create_monitoring_task(
    task: MonitoringTaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Only admin can create tasks
    if current_user.role != "Admin":
        raise HTTPException(status_code=403, detail="Only admins can create monitoring tasks")
    
    # Verify assigned user exists
    assigned_user = db.query(User).filter(User.id == task.assigned_to_id).first()
    if not assigned_user:
        raise HTTPException(status_code=404, detail="Assigned user not found")

    db_task = MonitoringTask(**task.dict())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

@router.get("/monitoring-tasks", response_model=List[MonitoringTaskResponse])
async def read_monitoring_tasks(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    tasks = db.query(MonitoringTask)
    if current_user.role != "Admin":
        tasks = tasks.filter(MonitoringTask.assigned_to_id == current_user.id)
    return tasks.offset(skip).limit(limit).all()

@router.get("/monitoring-tasks/{task_id}", response_model=MonitoringTaskResponse)
async def read_monitoring_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    task = db.query(MonitoringTask).filter(MonitoringTask.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    if current_user.role != "Admin" and task.assigned_to_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this task")
    return task

@router.put("/monitoring-tasks/{task_id}/complete")
async def complete_monitoring_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    task = db.query(MonitoringTask).filter(MonitoringTask.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    if current_user.role != "Admin" and task.assigned_to_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to complete this task")
    
    task.last_completed_date = datetime.utcnow()
    db.commit()
    return {"detail": "Task marked as completed"}

@router.delete("/monitoring-tasks/{task_id}")
async def delete_monitoring_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    if current_user.role != "Admin":
        raise HTTPException(status_code=403, detail="Only admins can delete monitoring tasks")
    
    task = db.query(MonitoringTask).filter(MonitoringTask.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    
    db.delete(task)
    db.commit()
    return {"detail": "Task deleted"}

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from utils.database import get_db
from utils.security import get_current_active_user
from models import POAM, User, POAMStatus, System
from pydantic import BaseModel

router = APIRouter()

class POAMBase(BaseModel):
    system_id: int
    description: str
    milestone_date: datetime
    status: POAMStatus

class POAMCreate(POAMBase):
    pass

class POAMResponse(POAMBase):
    id: int

    class Config:
        from_attributes = True

@router.post("/poams", response_model=POAMResponse)
async def create_poam(
    poam: POAMCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Verify system exists and user has access
    system = db.query(System).filter(System.id == poam.system_id).first()
    if not system:
        raise HTTPException(status_code=404, detail="System not found")
    if system.owner_id != current_user.id and current_user.role != "Admin":
        raise HTTPException(status_code=403, detail="Not authorized to create POA&M for this system")

    db_poam = POAM(**poam.dict())
    db.add(db_poam)
    db.commit()
    db.refresh(db_poam)
    return db_poam

@router.get("/poams", response_model=List[POAMResponse])
async def read_poams(
    skip: int = 0,
    limit: int = 100,
    system_id: int = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    query = db.query(POAM)
    if system_id:
        query = query.filter(POAM.system_id == system_id)
    poams = query.offset(skip).limit(limit).all()
    return poams

@router.get("/poams/{poam_id}", response_model=POAMResponse)
async def read_poam(
    poam_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    poam = db.query(POAM).filter(POAM.id == poam_id).first()
    if poam is None:
        raise HTTPException(status_code=404, detail="POA&M not found")
    return poam

@router.put("/poams/{poam_id}", response_model=POAMResponse)
async def update_poam(
    poam_id: int,
    poam: POAMCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    db_poam = db.query(POAM).filter(POAM.id == poam_id).first()
    if db_poam is None:
        raise HTTPException(status_code=404, detail="POA&M not found")
    
    # Verify user has access to the system
    system = db.query(System).filter(System.id == db_poam.system_id).first()
    if system.owner_id != current_user.id and current_user.role != "Admin":
        raise HTTPException(status_code=403, detail="Not authorized to update this POA&M")
    
    for key, value in poam.dict().items():
        setattr(db_poam, key, value)
    
    db.commit()
    db.refresh(db_poam)
    return db_poam

@router.delete("/poams/{poam_id}")
async def delete_poam(
    poam_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    poam = db.query(POAM).filter(POAM.id == poam_id).first()
    if poam is None:
        raise HTTPException(status_code=404, detail="POA&M not found")
    
    # Verify user has access to the system
    system = db.query(System).filter(System.id == poam.system_id).first()
    if system.owner_id != current_user.id and current_user.role != "Admin":
        raise HTTPException(status_code=403, detail="Not authorized to delete this POA&M")
    
    db.delete(poam)
    db.commit()
    return {"detail": "POA&M deleted"}

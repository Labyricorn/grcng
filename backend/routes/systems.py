from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from utils.database import get_db
from utils.security import get_current_active_user
from models import System, User, RiskLevel, SystemStatus
from pydantic import BaseModel

router = APIRouter()

class SystemBase(BaseModel):
    name: str
    risk_level: RiskLevel
    status: SystemStatus

class SystemCreate(SystemBase):
    pass

class SystemResponse(SystemBase):
    id: int
    owner_id: int

    class Config:
        from_attributes = True

@router.post("/systems", response_model=SystemResponse)
async def create_system(
    system: SystemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    db_system = System(
        name=system.name,
        owner_id=current_user.id,
        risk_level=system.risk_level,
        status=system.status
    )
    db.add(db_system)
    db.commit()
    db.refresh(db_system)
    return db_system

@router.get("/systems", response_model=List[SystemResponse])
async def read_systems(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    systems = db.query(System).offset(skip).limit(limit).all()
    return systems

@router.get("/systems/{system_id}", response_model=SystemResponse)
async def read_system(
    system_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    system = db.query(System).filter(System.id == system_id).first()
    if system is None:
        raise HTTPException(status_code=404, detail="System not found")
    return system

@router.put("/systems/{system_id}", response_model=SystemResponse)
async def update_system(
    system_id: int,
    system: SystemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    db_system = db.query(System).filter(System.id == system_id).first()
    if db_system is None:
        raise HTTPException(status_code=404, detail="System not found")
    if db_system.owner_id != current_user.id and current_user.role != "Admin":
        raise HTTPException(status_code=403, detail="Not authorized to update this system")
    
    for key, value in system.dict().items():
        setattr(db_system, key, value)
    
    db.commit()
    db.refresh(db_system)
    return db_system

@router.delete("/systems/{system_id}")
async def delete_system(
    system_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    system = db.query(System).filter(System.id == system_id).first()
    if system is None:
        raise HTTPException(status_code=404, detail="System not found")
    if system.owner_id != current_user.id and current_user.role != "Admin":
        raise HTTPException(status_code=403, detail="Not authorized to delete this system")
    
    db.delete(system)
    db.commit()
    return {"detail": "System deleted"}

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import shutil
import os
from utils.database import get_db
from utils.security import get_current_active_user
from models import Document, User, System, POAM
from pydantic import BaseModel

router = APIRouter()

UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

class DocumentBase(BaseModel):
    system_id: Optional[int] = None
    poam_id: Optional[int] = None
    filename: str

class DocumentCreate(DocumentBase):
    pass

class DocumentResponse(DocumentBase):
    id: int
    filepath: str
    uploaded_by_id: int
    upload_date: datetime

    class Config:
        from_attributes = True

@router.post("/documents", response_model=DocumentResponse)
async def create_document(
    document: DocumentCreate,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Verify system/POAM exists and user has access
    if document.system_id:
        system = db.query(System).filter(System.id == document.system_id).first()
        if not system:
            raise HTTPException(status_code=404, detail="System not found")
        if system.owner_id != current_user.id and current_user.role != "Admin":
            raise HTTPException(status_code=403, detail="Not authorized to upload documents for this system")
    
    if document.poam_id:
        poam = db.query(POAM).filter(POAM.id == document.poam_id).first()
        if not poam:
            raise HTTPException(status_code=404, detail="POA&M not found")

    # Save file
    file_location = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_location, "wb+") as file_object:
        shutil.copyfileobj(file.file, file_object)

    # Create document record
    db_document = Document(
        system_id=document.system_id,
        poam_id=document.poam_id,
        filename=file.filename,
        filepath=file_location,
        uploaded_by_id=current_user.id
    )
    db.add(db_document)
    db.commit()
    db.refresh(db_document)
    return db_document

@router.get("/documents", response_model=List[DocumentResponse])
async def read_documents(
    skip: int = 0,
    limit: int = 100,
    system_id: Optional[int] = None,
    poam_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    query = db.query(Document)
    if system_id:
        query = query.filter(Document.system_id == system_id)
    if poam_id:
        query = query.filter(Document.poam_id == poam_id)
    documents = query.offset(skip).limit(limit).all()
    return documents

@router.get("/documents/{document_id}", response_model=DocumentResponse)
async def read_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    document = db.query(Document).filter(Document.id == document_id).first()
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return document

@router.delete("/documents/{document_id}")
async def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    document = db.query(Document).filter(Document.id == document_id).first()
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Verify user has access
    if document.uploaded_by_id != current_user.id and current_user.role != "Admin":
        raise HTTPException(status_code=403, detail="Not authorized to delete this document")
    
    # Delete file
    if os.path.exists(document.filepath):
        os.remove(document.filepath)
    
    # Delete record
    db.delete(document)
    db.commit()
    return {"detail": "Document deleted"}

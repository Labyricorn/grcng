from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

Base = declarative_base()

class UserRole(str, enum.Enum):
    ADMIN = "Admin"
    COMPLIANCE_OFFICER = "ComplianceOfficer"

class RiskLevel(str, enum.Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"

class SystemStatus(str, enum.Enum):
    ACTIVE = "Active"
    RETIRED = "Retired"

class POAMStatus(str, enum.Enum):
    PLANNED = "Planned"
    IN_PROGRESS = "In Progress"
    COMPLETED = "Completed"

class MonitoringFrequency(str, enum.Enum):
    MONTHLY = "Monthly"
    QUARTERLY = "Quarterly"
    ANNUALLY = "Annually"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password_hash = Column(String)
    role = Column(String)
    
    systems = relationship("System", back_populates="owner")
    documents = relationship("Document", back_populates="uploaded_by")
    monitoring_tasks = relationship("MonitoringTask", back_populates="assigned_to")

class System(Base):
    __tablename__ = "systems"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"))
    risk_level = Column(String)
    status = Column(String)
    
    owner = relationship("User", back_populates="systems")
    poams = relationship("POAM", back_populates="system")
    documents = relationship("Document", back_populates="system")

class POAM(Base):
    __tablename__ = "poams"
    
    id = Column(Integer, primary_key=True, index=True)
    system_id = Column(Integer, ForeignKey("systems.id"))
    description = Column(String)
    milestone_date = Column(DateTime)
    status = Column(String)
    
    system = relationship("System", back_populates="poams")
    documents = relationship("Document", back_populates="poam")

class Document(Base):
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    system_id = Column(Integer, ForeignKey("systems.id"), nullable=True)
    poam_id = Column(Integer, ForeignKey("poams.id"), nullable=True)
    filename = Column(String)
    filepath = Column(String)
    uploaded_by_id = Column(Integer, ForeignKey("users.id"))
    upload_date = Column(DateTime, default=datetime.utcnow)
    
    system = relationship("System", back_populates="documents")
    poam = relationship("POAM", back_populates="documents")
    uploaded_by = relationship("User", back_populates="documents")

class MonitoringTask(Base):
    __tablename__ = "monitoring_tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    frequency = Column(String)
    last_completed_date = Column(DateTime, nullable=True)
    assigned_to_id = Column(Integer, ForeignKey("users.id"))
    
    assigned_to = relationship("User", back_populates="monitoring_tasks")

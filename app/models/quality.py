"""Quality and safety models."""

from datetime import datetime
from enum import Enum

from sqlalchemy import (
    Column,
    DateTime,
    Enum as SQLEnum,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.core.database import Base


class InspectionStatus(str, Enum):
    """Inspection status enumeration."""

    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    PASSED = "passed"
    FAILED = "failed"
    CONDITIONAL = "conditional"


class SafetyIncidentSeverity(str, Enum):
    """Safety incident severity enumeration."""

    NEAR_MISS = "near_miss"
    MINOR = "minor"
    MODERATE = "moderate"
    SERIOUS = "serious"
    CRITICAL = "critical"


class PunchItemStatus(str, Enum):
    """Punch item status enumeration."""

    OPEN = "open"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    VERIFIED = "verified"


class Inspection(Base):
    """Inspection model."""

    __tablename__ = "inspections"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)

    inspection_number = Column(String, nullable=False, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)

    status = Column(SQLEnum(InspectionStatus), default=InspectionStatus.SCHEDULED, nullable=False)

    location = Column(String, nullable=True)
    inspector_name = Column(String, nullable=True)

    scheduled_date = Column(DateTime, nullable=True)
    completed_date = Column(DateTime, nullable=True)

    findings = Column(Text, nullable=True)
    corrective_actions = Column(Text, nullable=True)

    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Inspection(id={self.id}, inspection_number='{self.inspection_number}', title='{self.title}')>"


class SafetyIncident(Base):
    """Safety incident model."""

    __tablename__ = "safety_incidents"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)

    incident_number = Column(String, nullable=False, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)

    severity = Column(SQLEnum(SafetyIncidentSeverity), nullable=False)

    location = Column(String, nullable=True)
    incident_date = Column(DateTime, nullable=False)

    injured_person = Column(String, nullable=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=True)

    root_cause = Column(Text, nullable=True)
    corrective_actions = Column(Text, nullable=True)
    preventive_measures = Column(Text, nullable=True)

    reported_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    company = relationship("Company", back_populates="safety_incidents")

    def __repr__(self):
        return f"<SafetyIncident(id={self.id}, incident_number='{self.incident_number}', severity='{self.severity}')>"


class PunchItem(Base):
    """Punch item model."""

    __tablename__ = "punch_items"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)

    item_number = Column(String, nullable=False, index=True)
    description = Column(Text, nullable=False)

    status = Column(SQLEnum(PunchItemStatus), default=PunchItemStatus.OPEN, nullable=False)

    location = Column(String, nullable=True)
    trade = Column(String, nullable=True)

    responsible_company_id = Column(Integer, ForeignKey("companies.id"), nullable=True)
    assigned_to = Column(Integer, ForeignKey("users.id"), nullable=True)

    due_date = Column(DateTime, nullable=True)
    completed_date = Column(DateTime, nullable=True)
    verified_date = Column(DateTime, nullable=True)

    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    responsible_company = relationship("Company", back_populates="punch_items")

    def __repr__(self):
        return f"<PunchItem(id={self.id}, item_number='{self.item_number}', status='{self.status}')>"

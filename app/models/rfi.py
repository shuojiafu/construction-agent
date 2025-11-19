"""RFI (Request for Information) models."""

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


class RFIStatus(str, Enum):
    """RFI status enumeration."""

    OPEN = "open"
    IN_REVIEW = "in_review"
    ANSWERED = "answered"
    CLOSED = "closed"


class RFIPriority(str, Enum):
    """RFI priority enumeration."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RFI(Base):
    """RFI (Request for Information) model."""

    __tablename__ = "rfis"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)

    rfi_number = Column(String, nullable=False, index=True)
    subject = Column(String, nullable=False)
    question = Column(Text, nullable=False)

    status = Column(SQLEnum(RFIStatus), default=RFIStatus.OPEN, nullable=False)
    priority = Column(SQLEnum(RFIPriority), default=RFIPriority.MEDIUM, nullable=False)

    # References
    drawing_reference = Column(String, nullable=True)
    specification_section = Column(String, nullable=True)
    location = Column(String, nullable=True)

    # People
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    assigned_to = Column(Integer, ForeignKey("users.id"), nullable=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=True)

    # Dates
    due_date = Column(DateTime, nullable=True)
    answered_date = Column(DateTime, nullable=True)
    closed_date = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="rfis")
    created_by_user = relationship("User", foreign_keys=[created_by], back_populates="rfis")
    company = relationship("Company", back_populates="rfis")
    responses = relationship("RFIResponse", back_populates="rfi", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<RFI(id={self.id}, rfi_number='{self.rfi_number}', subject='{self.subject}')>"


class RFIResponse(Base):
    """RFI response model."""

    __tablename__ = "rfi_responses"

    id = Column(Integer, primary_key=True, index=True)
    rfi_id = Column(Integer, ForeignKey("rfis.id"), nullable=False)

    response = Column(Text, nullable=False)
    responded_by = Column(Integer, ForeignKey("users.id"), nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    rfi = relationship("RFI", back_populates="responses")

    def __repr__(self):
        return f"<RFIResponse(id={self.id}, rfi_id={self.rfi_id})>"

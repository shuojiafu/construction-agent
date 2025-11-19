"""Submittal models."""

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


class SubmittalStatus(str, Enum):
    """Submittal status enumeration."""

    PENDING = "pending"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    APPROVED_AS_NOTED = "approved_as_noted"
    REVISE_AND_RESUBMIT = "revise_and_resubmit"
    REJECTED = "rejected"


class SubmittalType(str, Enum):
    """Submittal type enumeration."""

    PRODUCT_DATA = "product_data"
    SHOP_DRAWINGS = "shop_drawings"
    SAMPLES = "samples"
    MIX_DESIGNS = "mix_designs"
    TEST_REPORTS = "test_reports"
    OTHER = "other"


class Submittal(Base):
    """Submittal model."""

    __tablename__ = "submittals"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)

    submittal_number = Column(String, nullable=False, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)

    submittal_type = Column(SQLEnum(SubmittalType), nullable=False)
    status = Column(SQLEnum(SubmittalStatus), default=SubmittalStatus.PENDING, nullable=False)

    specification_section = Column(String, nullable=True)

    submitted_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=True)

    submitted_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    due_date = Column(DateTime, nullable=True)
    reviewed_date = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="submittals")
    company = relationship("Company", back_populates="submittals")
    reviews = relationship("SubmittalReview", back_populates="submittal", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Submittal(id={self.id}, submittal_number='{self.submittal_number}', title='{self.title}')>"


class SubmittalReview(Base):
    """Submittal review model."""

    __tablename__ = "submittal_reviews"

    id = Column(Integer, primary_key=True, index=True)
    submittal_id = Column(Integer, ForeignKey("submittals.id"), nullable=False)

    status = Column(SQLEnum(SubmittalStatus), nullable=False)
    comments = Column(Text, nullable=True)

    reviewed_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    reviewed_date = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    submittal = relationship("Submittal", back_populates="reviews")

    def __repr__(self):
        return f"<SubmittalReview(id={self.id}, submittal_id={self.submittal_id}, status='{self.status}')>"

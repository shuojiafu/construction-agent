"""Directory models for companies and contacts."""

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


class CompanyType(str, Enum):
    """Company type enumeration."""

    GENERAL_CONTRACTOR = "general_contractor"
    SUBCONTRACTOR = "subcontractor"
    SUPPLIER = "supplier"
    ARCHITECT = "architect"
    ENGINEER = "engineer"
    OWNER = "owner"
    CONSULTANT = "consultant"
    OTHER = "other"


class Company(Base):
    """Company model."""

    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, nullable=False, index=True)
    company_type = Column(SQLEnum(CompanyType), nullable=False)

    # Contact Information
    address = Column(String, nullable=True)
    city = Column(String, nullable=True)
    state = Column(String, nullable=True)
    zip_code = Column(String, nullable=True)
    country = Column(String, default="USA")

    phone = Column(String, nullable=True)
    email = Column(String, nullable=True)
    website = Column(String, nullable=True)

    # Business Information
    tax_id = Column(String, nullable=True)
    license_number = Column(String, nullable=True)

    notes = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    contacts = relationship("Contact", back_populates="company", cascade="all, delete-orphan")
    project_members = relationship("ProjectMember", back_populates="company")
    invoices = relationship("Invoice", back_populates="company")
    rfis = relationship("RFI", back_populates="company")
    submittals = relationship("Submittal", back_populates="company")
    labor_logs = relationship("LaborLog", back_populates="company")
    safety_incidents = relationship("SafetyIncident", back_populates="company")
    punch_items = relationship("PunchItem", back_populates="responsible_company")

    def __repr__(self):
        return f"<Company(id={self.id}, name='{self.name}', type='{self.company_type}')>"


class Contact(Base):
    """Contact model."""

    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)

    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    title = Column(String, nullable=True)

    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    mobile = Column(String, nullable=True)

    notes = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    company = relationship("Company", back_populates="contacts")

    @property
    def full_name(self):
        """Get full name."""
        return f"{self.first_name} {self.last_name}"

    def __repr__(self):
        return f"<Contact(id={self.id}, name='{self.full_name}', company_id={self.company_id})>"

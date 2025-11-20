"""
Sector Management Models

This module defines sectors for organizing construction projects and data
across different industry verticals (Residential, Commercial, Infrastructure, etc.)
"""

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum

from app.core.database import Base


class SectorType(str, enum.Enum):
    """Types of construction sectors"""
    RESIDENTIAL = "RESIDENTIAL"
    COMMERCIAL = "COMMERCIAL"
    INFRASTRUCTURE = "INFRASTRUCTURE"
    INDUSTRIAL = "INDUSTRIAL"
    HEALTHCARE = "HEALTHCARE"
    EDUCATION = "EDUCATION"
    HOSPITALITY = "HOSPITALITY"
    TRANSPORTATION = "TRANSPORTATION"
    UTILITIES = "UTILITIES"
    ENERGY = "ENERGY"
    MIXED_USE = "MIXED_USE"


class DataSourceType(str, enum.Enum):
    """Types of data sources"""
    MANUAL_ENTRY = "MANUAL_ENTRY"
    CSV_UPLOAD = "CSV_UPLOAD"
    JSON_API = "JSON_API"
    XML_FEED = "XML_FEED"
    DATABASE_SYNC = "DATABASE_SYNC"
    IOT_SENSORS = "IOT_SENSORS"
    MOBILE_APP = "MOBILE_APP"
    EMAIL_IMPORT = "EMAIL_IMPORT"
    THIRD_PARTY_API = "THIRD_PARTY_API"
    WEB_SCRAPING = "WEB_SCRAPING"


class DataQualityStatus(str, enum.Enum):
    """Data quality validation status"""
    PENDING = "PENDING"
    VALIDATING = "VALIDATING"
    PASSED = "PASSED"
    FAILED = "FAILED"
    NEEDS_REVIEW = "NEEDS_REVIEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class Sector(Base):
    """
    Sector model for organizing construction data by industry vertical.
    Each sector can have specific data schemas, validation rules, and access controls.
    """
    __tablename__ = "sectors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, index=True)
    sector_type = Column(SQLEnum(SectorType), nullable=False, index=True)
    description = Column(Text)

    # Configuration
    is_active = Column(Boolean, default=True, nullable=False)
    data_schema = Column(JSON)  # JSON schema defining expected data structure
    validation_rules = Column(JSON)  # Custom validation rules for this sector
    access_controls = Column(JSON)  # Role-based access control settings

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    created_by_id = Column(Integer, ForeignKey("users.id"))

    # Relationships
    created_by = relationship("User", back_populates="sectors_created")
    projects = relationship("Project", back_populates="sector")
    data_batches = relationship("DataBatch", back_populates="sector", cascade="all, delete-orphan")
    sector_data = relationship("SectorData", back_populates="sector", cascade="all, delete-orphan")


class DataBatch(Base):
    """
    Represents a batch of data imported into a specific sector.
    Tracks the data quality validation process and results.
    """
    __tablename__ = "data_batches"

    id = Column(Integer, primary_key=True, index=True)
    batch_id = Column(String(100), unique=True, nullable=False, index=True)
    sector_id = Column(Integer, ForeignKey("sectors.id"), nullable=False, index=True)

    # Source information
    source_type = Column(SQLEnum(DataSourceType), nullable=False)
    source_name = Column(String(200))
    source_metadata = Column(JSON)  # Additional source information

    # Data quality tracking
    quality_status = Column(SQLEnum(DataQualityStatus), default=DataQualityStatus.PENDING, nullable=False, index=True)
    quality_score = Column(Integer)  # 0-100 quality score from AI validation
    quality_report = Column(JSON)  # Detailed quality analysis from AI

    # Statistics
    total_records = Column(Integer, default=0)
    valid_records = Column(Integer, default=0)
    invalid_records = Column(Integer, default=0)
    warning_records = Column(Integer, default=0)

    # Processing
    is_processed = Column(Boolean, default=False)
    processed_at = Column(DateTime(timezone=True))
    error_message = Column(Text)

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    uploaded_by_id = Column(Integer, ForeignKey("users.id"))
    reviewed_by_id = Column(Integer, ForeignKey("users.id"))
    reviewed_at = Column(DateTime(timezone=True))

    # Relationships
    sector = relationship("Sector", back_populates="data_batches")
    uploaded_by = relationship("User", foreign_keys=[uploaded_by_id])
    reviewed_by = relationship("User", foreign_keys=[reviewed_by_id])
    data_records = relationship("SectorData", back_populates="data_batch", cascade="all, delete-orphan")


class SectorData(Base):
    """
    Generic storage for sector-specific data records.
    Uses JSON to allow flexible schema per sector while maintaining queryability.
    """
    __tablename__ = "sector_data"

    id = Column(Integer, primary_key=True, index=True)
    sector_id = Column(Integer, ForeignKey("sectors.id"), nullable=False, index=True)
    batch_id = Column(Integer, ForeignKey("data_batches.id"), index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), index=True)

    # Data storage
    data_type = Column(String(100), nullable=False, index=True)  # e.g., "material_cost", "labor_hours"
    data_category = Column(String(100), index=True)  # Additional categorization
    data_payload = Column(JSON, nullable=False)  # The actual data

    # Quality tracking
    quality_status = Column(SQLEnum(DataQualityStatus), default=DataQualityStatus.PENDING, nullable=False)
    quality_issues = Column(JSON)  # List of validation issues found by AI
    quality_suggestions = Column(JSON)  # AI-suggested corrections

    # Validation flags
    is_valid = Column(Boolean, default=True)
    is_reviewed = Column(Boolean, default=False)
    is_archived = Column(Boolean, default=False)

    # Reference data
    reference_id = Column(String(200), index=True)  # External reference ID
    tags = Column(JSON)  # Searchable tags

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    created_by_id = Column(Integer, ForeignKey("users.id"))

    # Relationships
    sector = relationship("Sector", back_populates="sector_data")
    data_batch = relationship("DataBatch", back_populates="data_records")
    project = relationship("Project")
    created_by = relationship("User")


class DataQualityRule(Base):
    """
    Configurable data quality rules that the AI agent uses for validation.
    Can be sector-specific or global.
    """
    __tablename__ = "data_quality_rules"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)

    # Rule configuration
    sector_id = Column(Integer, ForeignKey("sectors.id"), index=True)  # NULL = global rule
    data_type = Column(String(100), index=True)  # Which data type this applies to
    rule_type = Column(String(50), nullable=False)  # e.g., "completeness", "format", "range", "consistency"

    # Rule definition
    rule_definition = Column(JSON, nullable=False)  # The actual validation logic
    severity = Column(String(20), default="ERROR")  # ERROR, WARNING, INFO
    is_active = Column(Boolean, default=True)

    # AI configuration
    use_ai_validation = Column(Boolean, default=False)  # Whether AI should validate this rule
    ai_prompt_template = Column(Text)  # Custom prompt for AI validation

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    created_by_id = Column(Integer, ForeignKey("users.id"))

    # Relationships
    sector = relationship("Sector")
    created_by = relationship("User")

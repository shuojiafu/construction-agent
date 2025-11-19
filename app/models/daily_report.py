"""Daily report models."""

from datetime import datetime
from enum import Enum

from sqlalchemy import (
    Column,
    Date,
    DateTime,
    Enum as SQLEnum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.core.database import Base


class WeatherCondition(str, Enum):
    """Weather condition enumeration."""

    SUNNY = "sunny"
    PARTLY_CLOUDY = "partly_cloudy"
    CLOUDY = "cloudy"
    RAINY = "rainy"
    STORMY = "stormy"
    SNOWY = "snowy"
    FOGGY = "foggy"


class DailyReport(Base):
    """Daily report model."""

    __tablename__ = "daily_reports"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)

    report_date = Column(Date, nullable=False, index=True)

    work_performed = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)
    issues = Column(Text, nullable=True)
    safety_notes = Column(Text, nullable=True)

    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="daily_reports")
    created_by_user = relationship("User", back_populates="daily_reports")
    weather_logs = relationship("WeatherLog", back_populates="daily_report", cascade="all, delete-orphan")
    labor_logs = relationship("LaborLog", back_populates="daily_report", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<DailyReport(id={self.id}, project_id={self.project_id}, date={self.report_date})>"


class WeatherLog(Base):
    """Weather log model."""

    __tablename__ = "weather_logs"

    id = Column(Integer, primary_key=True, index=True)
    daily_report_id = Column(Integer, ForeignKey("daily_reports.id"), nullable=False)

    time_of_day = Column(String, nullable=False)  # morning, afternoon, evening
    condition = Column(SQLEnum(WeatherCondition), nullable=False)

    temperature_high = Column(Float, nullable=True)
    temperature_low = Column(Float, nullable=True)
    precipitation = Column(Float, nullable=True)  # inches
    wind_speed = Column(Float, nullable=True)  # mph

    notes = Column(Text, nullable=True)

    # Relationships
    daily_report = relationship("DailyReport", back_populates="weather_logs")

    def __repr__(self):
        return f"<WeatherLog(id={self.id}, condition='{self.condition}')>"


class LaborLog(Base):
    """Labor log model."""

    __tablename__ = "labor_logs"

    id = Column(Integer, primary_key=True, index=True)
    daily_report_id = Column(Integer, ForeignKey("daily_reports.id"), nullable=False)

    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    trade = Column(String, nullable=False)

    workers_count = Column(Integer, nullable=False, default=0)
    hours_worked = Column(Float, nullable=False, default=0.0)

    notes = Column(Text, nullable=True)

    # Relationships
    daily_report = relationship("DailyReport", back_populates="labor_logs")
    company = relationship("Company", back_populates="labor_logs")

    def __repr__(self):
        return f"<LaborLog(id={self.id}, trade='{self.trade}', workers={self.workers_count})>"

"""Financial management models."""

from datetime import datetime
from enum import Enum

from sqlalchemy import (
    Column,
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


class BudgetStatus(str, Enum):
    """Budget status enumeration."""

    DRAFT = "draft"
    APPROVED = "approved"
    REVISED = "revised"


class ChangeOrderStatus(str, Enum):
    """Change order status enumeration."""

    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    IMPLEMENTED = "implemented"


class InvoiceStatus(str, Enum):
    """Invoice status enumeration."""

    DRAFT = "draft"
    SUBMITTED = "submitted"
    APPROVED = "approved"
    PAID = "paid"
    REJECTED = "rejected"


class Budget(Base):
    """Budget model."""

    __tablename__ = "budgets"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)

    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)

    total_amount = Column(Float, nullable=False, default=0.0)
    spent_amount = Column(Float, nullable=False, default=0.0)
    committed_amount = Column(Float, nullable=False, default=0.0)

    status = Column(SQLEnum(BudgetStatus), default=BudgetStatus.DRAFT, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="budgets")
    cost_codes = relationship("CostCode", back_populates="budget", cascade="all, delete-orphan")

    @property
    def remaining_amount(self):
        """Calculate remaining budget amount."""
        return self.total_amount - self.spent_amount - self.committed_amount

    def __repr__(self):
        return f"<Budget(id={self.id}, project_id={self.project_id}, name='{self.name}')>"


class CostCode(Base):
    """Cost code model."""

    __tablename__ = "cost_codes"

    id = Column(Integer, primary_key=True, index=True)
    budget_id = Column(Integer, ForeignKey("budgets.id"), nullable=False)

    code = Column(String, nullable=False, index=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)

    budgeted_amount = Column(Float, nullable=False, default=0.0)
    actual_amount = Column(Float, nullable=False, default=0.0)

    parent_id = Column(Integer, ForeignKey("cost_codes.id"), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    budget = relationship("Budget", back_populates="cost_codes")
    parent = relationship("CostCode", remote_side=[id], backref="children")

    def __repr__(self):
        return f"<CostCode(id={self.id}, code='{self.code}', name='{self.name}')>"


class ChangeOrder(Base):
    """Change order model."""

    __tablename__ = "change_orders"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)

    number = Column(String, nullable=False, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)

    amount = Column(Float, nullable=False, default=0.0)
    time_impact_days = Column(Integer, nullable=True)

    status = Column(SQLEnum(ChangeOrderStatus), default=ChangeOrderStatus.PENDING, nullable=False)

    requested_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    approved_by = Column(Integer, ForeignKey("users.id"), nullable=True)

    requested_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    approved_date = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="change_orders")

    def __repr__(self):
        return f"<ChangeOrder(id={self.id}, number='{self.number}', title='{self.title}')>"


class Invoice(Base):
    """Invoice model."""

    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)

    invoice_number = Column(String, unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)

    amount = Column(Float, nullable=False)
    tax_amount = Column(Float, nullable=False, default=0.0)
    total_amount = Column(Float, nullable=False)

    status = Column(SQLEnum(InvoiceStatus), default=InvoiceStatus.DRAFT, nullable=False)

    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)

    invoice_date = Column(DateTime, nullable=False)
    due_date = Column(DateTime, nullable=True)
    paid_date = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    company = relationship("Company", back_populates="invoices")

    def __repr__(self):
        return f"<Invoice(id={self.id}, invoice_number='{self.invoice_number}', amount={self.total_amount})>"

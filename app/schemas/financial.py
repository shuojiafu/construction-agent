"""Financial schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from app.models.financial import BudgetStatus, ChangeOrderStatus, InvoiceStatus


class BudgetBase(BaseModel):
    """Base budget schema."""

    name: str
    description: Optional[str] = None
    total_amount: float


class BudgetCreate(BudgetBase):
    """Schema for creating a budget."""

    pass


class BudgetUpdate(BaseModel):
    """Schema for updating a budget."""

    name: Optional[str] = None
    description: Optional[str] = None
    total_amount: Optional[float] = None
    status: Optional[BudgetStatus] = None


class BudgetResponse(BudgetBase):
    """Schema for budget response."""

    id: int
    project_id: int
    spent_amount: float
    committed_amount: float
    status: BudgetStatus
    created_at: datetime

    class Config:
        from_attributes = True


class CostCodeCreate(BaseModel):
    """Schema for creating a cost code."""

    code: str
    name: str
    description: Optional[str] = None
    budgeted_amount: float
    parent_id: Optional[int] = None


class CostCodeResponse(BaseModel):
    """Schema for cost code response."""

    id: int
    budget_id: int
    code: str
    name: str
    description: Optional[str] = None
    budgeted_amount: float
    actual_amount: float
    parent_id: Optional[int] = None

    class Config:
        from_attributes = True


class ChangeOrderCreate(BaseModel):
    """Schema for creating a change order."""

    number: str
    title: str
    description: str
    amount: float
    time_impact_days: Optional[int] = None


class ChangeOrderUpdate(BaseModel):
    """Schema for updating a change order."""

    title: Optional[str] = None
    description: Optional[str] = None
    amount: Optional[float] = None
    time_impact_days: Optional[int] = None
    status: Optional[ChangeOrderStatus] = None


class ChangeOrderResponse(BaseModel):
    """Schema for change order response."""

    id: int
    project_id: int
    number: str
    title: str
    description: str
    amount: float
    time_impact_days: Optional[int] = None
    status: ChangeOrderStatus
    requested_by: int
    requested_date: datetime
    approved_by: Optional[int] = None
    approved_date: Optional[datetime] = None

    class Config:
        from_attributes = True


class InvoiceCreate(BaseModel):
    """Schema for creating an invoice."""

    invoice_number: str
    description: Optional[str] = None
    amount: float
    tax_amount: float = 0.0
    company_id: int
    invoice_date: datetime
    due_date: Optional[datetime] = None


class InvoiceResponse(BaseModel):
    """Schema for invoice response."""

    id: int
    project_id: int
    invoice_number: str
    description: Optional[str] = None
    amount: float
    tax_amount: float
    total_amount: float
    status: InvoiceStatus
    company_id: int
    invoice_date: datetime
    due_date: Optional[datetime] = None
    paid_date: Optional[datetime] = None

    class Config:
        from_attributes = True

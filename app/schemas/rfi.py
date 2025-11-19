"""RFI schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from app.models.rfi import RFIStatus, RFIPriority


class RFIBase(BaseModel):
    """Base RFI schema."""

    rfi_number: str
    subject: str
    question: str
    priority: RFIPriority = RFIPriority.MEDIUM
    drawing_reference: Optional[str] = None
    specification_section: Optional[str] = None
    location: Optional[str] = None


class RFICreate(RFIBase):
    """Schema for creating an RFI."""

    assigned_to: Optional[int] = None
    company_id: Optional[int] = None
    due_date: Optional[datetime] = None


class RFIUpdate(BaseModel):
    """Schema for updating an RFI."""

    subject: Optional[str] = None
    question: Optional[str] = None
    status: Optional[RFIStatus] = None
    priority: Optional[RFIPriority] = None
    assigned_to: Optional[int] = None
    due_date: Optional[datetime] = None


class RFIResponse(RFIBase):
    """Schema for RFI response."""

    id: int
    project_id: int
    status: RFIStatus
    created_by: int
    assigned_to: Optional[int] = None
    company_id: Optional[int] = None
    due_date: Optional[datetime] = None
    answered_date: Optional[datetime] = None
    closed_date: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class RFIResponseCreate(BaseModel):
    """Schema for creating an RFI response."""

    response: str


class RFIResponseItemResponse(BaseModel):
    """Schema for RFI response item."""

    id: int
    rfi_id: int
    response: str
    responded_by: int
    created_at: datetime

    class Config:
        from_attributes = True

"""Submittal schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from app.models.submittal import SubmittalStatus, SubmittalType


class SubmittalBase(BaseModel):
    """Base submittal schema."""

    submittal_number: str
    title: str
    description: Optional[str] = None
    submittal_type: SubmittalType
    specification_section: Optional[str] = None


class SubmittalCreate(SubmittalBase):
    """Schema for creating a submittal."""

    company_id: Optional[int] = None
    due_date: Optional[datetime] = None


class SubmittalUpdate(BaseModel):
    """Schema for updating a submittal."""

    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[SubmittalStatus] = None
    due_date: Optional[datetime] = None


class SubmittalResponse(SubmittalBase):
    """Schema for submittal response."""

    id: int
    project_id: int
    status: SubmittalStatus
    submitted_by: int
    company_id: Optional[int] = None
    submitted_date: datetime
    due_date: Optional[datetime] = None
    reviewed_date: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class SubmittalReviewCreate(BaseModel):
    """Schema for creating a submittal review."""

    status: SubmittalStatus
    comments: Optional[str] = None


class SubmittalReviewResponse(BaseModel):
    """Schema for submittal review response."""

    id: int
    submittal_id: int
    status: SubmittalStatus
    comments: Optional[str] = None
    reviewed_by: int
    reviewed_date: datetime

    class Config:
        from_attributes = True

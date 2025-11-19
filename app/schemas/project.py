"""Project schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from app.models.project import ProjectStatus, ProjectRole


class ProjectBase(BaseModel):
    """Base project schema."""

    project_number: str
    name: str
    description: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    country: str = "USA"
    total_budget: Optional[float] = None
    currency: str = "USD"


class ProjectCreate(ProjectBase):
    """Schema for creating a project."""

    start_date: Optional[datetime] = None
    estimated_completion_date: Optional[datetime] = None


class ProjectUpdate(BaseModel):
    """Schema for updating a project."""

    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[ProjectStatus] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    total_budget: Optional[float] = None
    start_date: Optional[datetime] = None
    estimated_completion_date: Optional[datetime] = None
    actual_completion_date: Optional[datetime] = None


class ProjectResponse(ProjectBase):
    """Schema for project response."""

    id: int
    status: ProjectStatus
    start_date: Optional[datetime] = None
    estimated_completion_date: Optional[datetime] = None
    actual_completion_date: Optional[datetime] = None
    created_at: datetime
    created_by: int

    class Config:
        from_attributes = True


class ProjectMemberCreate(BaseModel):
    """Schema for adding a project member."""

    user_id: int
    role: ProjectRole
    company_id: Optional[int] = None


class ProjectMemberResponse(BaseModel):
    """Schema for project member response."""

    id: int
    project_id: int
    user_id: int
    role: ProjectRole
    company_id: Optional[int] = None
    added_at: datetime

    class Config:
        from_attributes = True

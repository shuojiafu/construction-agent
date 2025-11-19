"""Document schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from app.models.document import DocumentType, DocumentStatus


class DocumentBase(BaseModel):
    """Base document schema."""

    name: str
    description: Optional[str] = None
    document_type: DocumentType
    folder_path: Optional[str] = None


class DocumentCreate(DocumentBase):
    """Schema for creating a document."""

    pass


class DocumentUpdate(BaseModel):
    """Schema for updating a document."""

    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[DocumentStatus] = None
    folder_path: Optional[str] = None


class DocumentResponse(DocumentBase):
    """Schema for document response."""

    id: int
    project_id: int
    file_path: str
    file_size: int
    mime_type: Optional[str] = None
    status: DocumentStatus
    uploaded_by: int
    created_at: datetime

    class Config:
        from_attributes = True


class DocumentVersionResponse(BaseModel):
    """Schema for document version response."""

    id: int
    document_id: int
    version_number: int
    file_path: str
    file_size: int
    notes: Optional[str] = None
    is_current: bool
    uploaded_by: int
    created_at: datetime

    class Config:
        from_attributes = True

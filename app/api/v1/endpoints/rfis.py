"""RFI endpoints."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.models.rfi import RFI, RFIResponse as RFIResponseModel
from app.models.user import User
from app.schemas.rfi import (
    RFICreate,
    RFIUpdate,
    RFIResponse,
    RFIResponseCreate,
    RFIResponseItemResponse,
)

router = APIRouter()


@router.post("/{project_id}/rfis", response_model=RFIResponse, status_code=status.HTTP_201_CREATED)
def create_rfi(
    project_id: int,
    rfi_in: RFICreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new RFI."""
    rfi = RFI(
        project_id=project_id,
        **rfi_in.model_dump(),
        created_by=current_user.id,
    )
    db.add(rfi)
    db.commit()
    db.refresh(rfi)
    return rfi


@router.get("/{project_id}/rfis", response_model=List[RFIResponse])
def list_rfis(
    project_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all RFIs for a project."""
    rfis = db.query(RFI).filter(RFI.project_id == project_id).offset(skip).limit(limit).all()
    return rfis


@router.get("/{project_id}/rfis/{rfi_id}", response_model=RFIResponse)
def get_rfi(
    project_id: int,
    rfi_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a specific RFI."""
    rfi = db.query(RFI).filter(RFI.id == rfi_id, RFI.project_id == project_id).first()
    if not rfi:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="RFI not found"
        )
    return rfi


@router.patch("/{project_id}/rfis/{rfi_id}", response_model=RFIResponse)
def update_rfi(
    project_id: int,
    rfi_id: int,
    rfi_in: RFIUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update an RFI."""
    rfi = db.query(RFI).filter(RFI.id == rfi_id, RFI.project_id == project_id).first()
    if not rfi:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="RFI not found"
        )

    update_data = rfi_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(rfi, field, value)

    db.commit()
    db.refresh(rfi)
    return rfi


@router.post("/{project_id}/rfis/{rfi_id}/responses", response_model=RFIResponseItemResponse, status_code=status.HTTP_201_CREATED)
def create_rfi_response(
    project_id: int,
    rfi_id: int,
    response_in: RFIResponseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Add a response to an RFI."""
    rfi = db.query(RFI).filter(RFI.id == rfi_id, RFI.project_id == project_id).first()
    if not rfi:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="RFI not found"
        )

    response = RFIResponseModel(
        rfi_id=rfi_id,
        **response_in.model_dump(),
        responded_by=current_user.id,
    )
    db.add(response)
    db.commit()
    db.refresh(response)
    return response


@router.get("/{project_id}/rfis/{rfi_id}/responses", response_model=List[RFIResponseItemResponse])
def list_rfi_responses(
    project_id: int,
    rfi_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all responses for an RFI."""
    responses = db.query(RFIResponseModel).filter(RFIResponseModel.rfi_id == rfi_id).all()
    return responses

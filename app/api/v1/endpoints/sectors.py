"""
Sector Management API Endpoints

Provides endpoints for managing sectors and sector-specific configurations.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import Base
from app.api.v1.dependencies import get_db, get_current_user
from app.models.user import User
from app.models.sector import Sector, SectorType
from app.schemas.sector import (
    SectorCreate,
    SectorUpdate,
    SectorResponse,
)

router = APIRouter()


@router.post("/", response_model=SectorResponse, status_code=status.HTTP_201_CREATED)
def create_sector(
    sector_data: SectorCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Create a new sector

    Requires authentication. Creates a new sector for organizing construction data.
    """
    # Check if sector with same name already exists
    existing_sector = db.query(Sector).filter(Sector.name == sector_data.name).first()
    if existing_sector:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Sector with name '{sector_data.name}' already exists",
        )

    # Create new sector
    sector = Sector(
        name=sector_data.name,
        sector_type=sector_data.sector_type,
        description=sector_data.description,
        is_active=sector_data.is_active,
        data_schema=sector_data.data_schema,
        validation_rules=sector_data.validation_rules,
        access_controls=sector_data.access_controls,
        created_by_id=current_user.id,
    )

    db.add(sector)
    db.commit()
    db.refresh(sector)

    return sector


@router.get("/", response_model=List[SectorResponse])
def list_sectors(
    sector_type: Optional[SectorType] = None,
    is_active: Optional[bool] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    List all sectors

    Optionally filter by sector type and active status.
    Supports pagination via skip and limit parameters.
    """
    query = db.query(Sector)

    # Apply filters
    if sector_type is not None:
        query = query.filter(Sector.sector_type == sector_type)

    if is_active is not None:
        query = query.filter(Sector.is_active == is_active)

    # Apply pagination
    sectors = query.offset(skip).limit(limit).all()

    return sectors


@router.get("/{sector_id}", response_model=SectorResponse)
def get_sector(
    sector_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get a specific sector by ID

    Returns detailed information about the sector including its configuration.
    """
    sector = db.query(Sector).filter(Sector.id == sector_id).first()

    if not sector:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Sector {sector_id} not found",
        )

    return sector


@router.patch("/{sector_id}", response_model=SectorResponse)
def update_sector(
    sector_id: int,
    sector_update: SectorUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Update a sector

    Allows updating sector configuration, validation rules, and access controls.
    """
    sector = db.query(Sector).filter(Sector.id == sector_id).first()

    if not sector:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Sector {sector_id} not found",
        )

    # Update fields
    update_data = sector_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(sector, field, value)

    db.commit()
    db.refresh(sector)

    return sector


@router.delete("/{sector_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_sector(
    sector_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Delete a sector

    WARNING: This will also delete all associated data batches and sector data.
    Use with caution!
    """
    sector = db.query(Sector).filter(Sector.id == sector_id).first()

    if not sector:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Sector {sector_id} not found",
        )

    # Check if user is superuser (only superusers can delete sectors)
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only superusers can delete sectors",
        )

    db.delete(sector)
    db.commit()

    return None


@router.get("/{sector_id}/stats")
def get_sector_statistics(
    sector_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get statistics for a sector

    Returns metrics about data batches, quality scores, and data types.
    """
    from app.models.sector import DataBatch, SectorData
    from sqlalchemy import func

    sector = db.query(Sector).filter(Sector.id == sector_id).first()

    if not sector:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Sector {sector_id} not found",
        )

    # Get batch statistics
    batch_stats = (
        db.query(
            func.count(DataBatch.id).label("total_batches"),
            func.avg(DataBatch.quality_score).label("avg_quality_score"),
        )
        .filter(DataBatch.sector_id == sector_id)
        .first()
    )

    # Get record statistics
    record_stats = (
        db.query(
            func.count(SectorData.id).label("total_records"),
            func.sum(func.cast(SectorData.is_valid, db.bind.dialect.type_descriptor(db.Integer))).label("valid_records"),
        )
        .filter(SectorData.sector_id == sector_id)
        .first()
    )

    # Get data types
    data_types = (
        db.query(
            SectorData.data_type,
            func.count(SectorData.id).label("count"),
        )
        .filter(SectorData.sector_id == sector_id)
        .group_by(SectorData.data_type)
        .all()
    )

    return {
        "sector_id": sector.id,
        "sector_name": sector.name,
        "sector_type": sector.sector_type,
        "total_batches": batch_stats.total_batches or 0,
        "average_quality_score": round(batch_stats.avg_quality_score or 0, 2),
        "total_records": record_stats.total_records or 0,
        "valid_records": record_stats.valid_records or 0,
        "invalid_records": (record_stats.total_records or 0) - (record_stats.valid_records or 0),
        "data_types": [
            {"data_type": dt.data_type, "count": dt.count} for dt in data_types
        ],
    }

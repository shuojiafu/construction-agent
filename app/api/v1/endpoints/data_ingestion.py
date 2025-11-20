"""
Data Ingestion API Endpoints

Provides endpoints for ingesting data into sectors with AI-powered quality validation.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.database import Base
from app.api.v1.dependencies import get_db, get_current_user
from app.models.user import User
from app.models.sector import (
    Sector,
    DataBatch,
    SectorData,
    DataQualityStatus,
    DataQualityRule,
)
from app.schemas.sector import (
    DataIngestionRequest,
    DataIngestionResponse,
    DataBatchResponse,
    DataBatchListResponse,
    BatchApprovalRequest,
    BatchRejectionRequest,
    SectorDataQuery,
    SectorDataQueryResponse,
    SectorDataResponse,
    DataQualityRuleCreate,
    DataQualityRuleResponse,
)
from app.services.data_ingestion_service import DataIngestionPipeline

router = APIRouter()


@router.post("/ingest", response_model=DataIngestionResponse)
def ingest_data(
    request: DataIngestionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Ingest data into a sector with AI quality validation

    This endpoint:
    1. Accepts data from various sources
    2. Validates data quality using AI
    3. Stores data in sector-specific storage
    4. Returns quality report and batch information

    The data will be validated and a quality report will be generated.
    If auto_approve is True and quality score is high, data is automatically approved.
    """
    # Verify sector exists
    sector = db.query(Sector).filter(Sector.id == request.sector_id).first()
    if not sector:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Sector {request.sector_id} not found",
        )

    if not sector.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Sector {request.sector_id} is not active",
        )

    # Run ingestion pipeline
    try:
        pipeline = DataIngestionPipeline(db)
        batch = pipeline.ingest_data(
            data=request.data,
            sector_id=request.sector_id,
            source_type=request.source_type,
            data_type=request.data_type,
            source_name=request.source_name,
            source_metadata=request.source_metadata,
            user_id=current_user.id,
            auto_approve=request.auto_approve,
        )

        return DataIngestionResponse(
            batch_id=batch.batch_id,
            sector_id=batch.sector_id,
            quality_status=batch.quality_status,
            quality_score=batch.quality_score or 0,
            total_records=batch.total_records,
            valid_records=batch.valid_records,
            invalid_records=batch.invalid_records,
            quality_report=batch.quality_report or {},
            message=f"Data ingestion complete. Quality score: {batch.quality_score}/100. Status: {batch.quality_status}",
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Data ingestion failed: {str(e)}",
        )


@router.get("/batches", response_model=DataBatchListResponse)
def list_data_batches(
    sector_id: Optional[int] = None,
    quality_status: Optional[DataQualityStatus] = None,
    is_processed: Optional[bool] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    List data batches with optional filters

    Returns paginated list of data batches with quality information.
    """
    query = db.query(DataBatch)

    # Apply filters
    if sector_id is not None:
        query = query.filter(DataBatch.sector_id == sector_id)

    if quality_status is not None:
        query = query.filter(DataBatch.quality_status == quality_status)

    if is_processed is not None:
        query = query.filter(DataBatch.is_processed == is_processed)

    # Get total count
    total_count = query.count()

    # Apply pagination
    batches = query.order_by(DataBatch.created_at.desc()).offset(skip).limit(limit).all()

    return DataBatchListResponse(
        total_count=total_count,
        limit=limit,
        offset=skip,
        batches=batches,
    )


@router.get("/batches/{batch_id}", response_model=DataBatchResponse)
def get_batch_details(
    batch_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get detailed information about a data batch

    Returns the batch metadata, quality report, and statistics.
    """
    batch = db.query(DataBatch).filter(DataBatch.batch_id == batch_id).first()

    if not batch:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Batch {batch_id} not found",
        )

    return batch


@router.post("/batches/{batch_id}/approve", response_model=DataBatchResponse)
def approve_batch(
    batch_id: str,
    request: BatchApprovalRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Approve a data batch

    Marks the batch as approved and processes all associated records.
    Only batches with PASSED or NEEDS_REVIEW status can be approved.
    """
    try:
        pipeline = DataIngestionPipeline(db)
        batch = pipeline.approve_batch(batch_id=batch_id, user_id=current_user.id)
        return batch

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to approve batch: {str(e)}",
        )


@router.post("/batches/{batch_id}/reject", response_model=DataBatchResponse)
def reject_batch(
    batch_id: str,
    request: BatchRejectionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Reject a data batch

    Marks the batch as rejected with a reason.
    All associated records will be marked as invalid.
    """
    try:
        pipeline = DataIngestionPipeline(db)
        batch = pipeline.reject_batch(
            batch_id=batch_id,
            user_id=current_user.id,
            reason=request.reason,
        )
        return batch

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reject batch: {str(e)}",
        )


@router.get("/sectors/{sector_id}/data", response_model=SectorDataQueryResponse)
def query_sector_data(
    sector_id: int,
    data_type: Optional[str] = None,
    data_category: Optional[str] = None,
    project_id: Optional[int] = None,
    quality_status: Optional[DataQualityStatus] = None,
    is_valid: Optional[bool] = None,
    tags: Optional[str] = Query(None, description="Comma-separated list of tags"),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Query sector data with filters

    Returns paginated sector data records matching the specified criteria.
    Supports filtering by data type, category, project, quality status, and tags.
    """
    # Verify sector exists
    sector = db.query(Sector).filter(Sector.id == sector_id).first()
    if not sector:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Sector {sector_id} not found",
        )

    # Parse tags if provided
    tag_list = None
    if tags:
        tag_list = [t.strip() for t in tags.split(",")]

    # Query sector data
    try:
        pipeline = DataIngestionPipeline(db)
        results = pipeline.query_sector_data(
            sector_id=sector_id,
            data_type=data_type,
            data_category=data_category,
            project_id=project_id,
            quality_status=quality_status,
            is_valid=is_valid,
            tags=tag_list,
            limit=limit,
            offset=offset,
        )

        return SectorDataQueryResponse(**results)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to query sector data: {str(e)}",
        )


@router.get("/sectors/{sector_id}/data/{data_id}", response_model=SectorDataResponse)
def get_sector_data_record(
    sector_id: int,
    data_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get a specific sector data record

    Returns detailed information about a single data record including quality metadata.
    """
    record = (
        db.query(SectorData)
        .filter(SectorData.id == data_id, SectorData.sector_id == sector_id)
        .first()
    )

    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Data record {data_id} not found in sector {sector_id}",
        )

    return record


@router.delete("/sectors/{sector_id}/data/{data_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_sector_data_record(
    sector_id: int,
    data_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Delete a sector data record

    Permanently removes a data record from the sector.
    """
    record = (
        db.query(SectorData)
        .filter(SectorData.id == data_id, SectorData.sector_id == sector_id)
        .first()
    )

    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Data record {data_id} not found in sector {sector_id}",
        )

    db.delete(record)
    db.commit()

    return None


# ===== Data Quality Rules Endpoints =====


@router.post("/quality-rules", response_model=DataQualityRuleResponse, status_code=status.HTTP_201_CREATED)
def create_quality_rule(
    rule_data: DataQualityRuleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Create a data quality validation rule

    Rules can be sector-specific or global (sector_id = null).
    The AI agent will use these rules during data validation.
    """
    # If sector_id is specified, verify it exists
    if rule_data.sector_id:
        sector = db.query(Sector).filter(Sector.id == rule_data.sector_id).first()
        if not sector:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Sector {rule_data.sector_id} not found",
            )

    # Create rule
    rule = DataQualityRule(
        name=rule_data.name,
        description=rule_data.description,
        sector_id=rule_data.sector_id,
        data_type=rule_data.data_type,
        rule_type=rule_data.rule_type,
        rule_definition=rule_data.rule_definition,
        severity=rule_data.severity,
        is_active=rule_data.is_active,
        use_ai_validation=rule_data.use_ai_validation,
        ai_prompt_template=rule_data.ai_prompt_template,
        created_by_id=current_user.id,
    )

    db.add(rule)
    db.commit()
    db.refresh(rule)

    return rule


@router.get("/quality-rules", response_model=List[DataQualityRuleResponse])
def list_quality_rules(
    sector_id: Optional[int] = None,
    data_type: Optional[str] = None,
    is_active: Optional[bool] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    List data quality rules

    Returns all quality rules with optional filters.
    """
    query = db.query(DataQualityRule)

    # Apply filters
    if sector_id is not None:
        query = query.filter(DataQualityRule.sector_id == sector_id)

    if data_type is not None:
        query = query.filter(DataQualityRule.data_type == data_type)

    if is_active is not None:
        query = query.filter(DataQualityRule.is_active == is_active)

    # Apply pagination
    rules = query.offset(skip).limit(limit).all()

    return rules


@router.get("/quality-rules/{rule_id}", response_model=DataQualityRuleResponse)
def get_quality_rule(
    rule_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get a specific quality rule

    Returns detailed information about a quality validation rule.
    """
    rule = db.query(DataQualityRule).filter(DataQualityRule.id == rule_id).first()

    if not rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Quality rule {rule_id} not found",
        )

    return rule


@router.delete("/quality-rules/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_quality_rule(
    rule_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Delete a quality rule

    Removes a quality validation rule.
    """
    rule = db.query(DataQualityRule).filter(DataQualityRule.id == rule_id).first()

    if not rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Quality rule {rule_id} not found",
        )

    db.delete(rule)
    db.commit()

    return None

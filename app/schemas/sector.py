"""
Pydantic schemas for sector management and data ingestion
"""

from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

from app.models.sector import SectorType, DataSourceType, DataQualityStatus


# ===== Sector Schemas =====


class SectorBase(BaseModel):
    """Base sector schema"""
    name: str = Field(..., min_length=1, max_length=200)
    sector_type: SectorType
    description: Optional[str] = None
    is_active: bool = True
    data_schema: Optional[Dict[str, Any]] = None
    validation_rules: Optional[Dict[str, Any]] = None
    access_controls: Optional[Dict[str, Any]] = None


class SectorCreate(SectorBase):
    """Schema for creating a sector"""
    pass


class SectorUpdate(BaseModel):
    """Schema for updating a sector"""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    is_active: Optional[bool] = None
    data_schema: Optional[Dict[str, Any]] = None
    validation_rules: Optional[Dict[str, Any]] = None
    access_controls: Optional[Dict[str, Any]] = None


class SectorResponse(SectorBase):
    """Schema for sector response"""
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    created_by_id: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)


# ===== Data Batch Schemas =====


class DataBatchBase(BaseModel):
    """Base data batch schema"""
    source_type: DataSourceType
    source_name: Optional[str] = None
    source_metadata: Optional[Dict[str, Any]] = None


class DataBatchCreate(DataBatchBase):
    """Schema for creating a data batch (via ingestion)"""
    pass


class DataBatchResponse(DataBatchBase):
    """Schema for data batch response"""
    id: int
    batch_id: str
    sector_id: int
    quality_status: DataQualityStatus
    quality_score: Optional[int] = None
    quality_report: Optional[Dict[str, Any]] = None
    total_records: int
    valid_records: int
    invalid_records: int
    warning_records: int
    is_processed: bool
    processed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    uploaded_by_id: Optional[int] = None
    reviewed_by_id: Optional[int] = None
    reviewed_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class DataBatchListResponse(BaseModel):
    """Schema for paginated list of data batches"""
    total_count: int
    limit: int
    offset: int
    batches: List[DataBatchResponse]


# ===== Sector Data Schemas =====


class SectorDataBase(BaseModel):
    """Base sector data schema"""
    data_type: str = Field(..., min_length=1, max_length=100)
    data_category: Optional[str] = Field(None, max_length=100)
    data_payload: Dict[str, Any]
    project_id: Optional[int] = None
    reference_id: Optional[str] = None
    tags: Optional[List[str]] = None


class SectorDataCreate(SectorDataBase):
    """Schema for creating sector data"""
    pass


class SectorDataResponse(SectorDataBase):
    """Schema for sector data response"""
    id: int
    sector_id: int
    batch_id: Optional[int] = None
    quality_status: DataQualityStatus
    quality_issues: Optional[List[Dict[str, Any]]] = None
    quality_suggestions: Optional[List[Dict[str, Any]]] = None
    is_valid: bool
    is_reviewed: bool
    is_archived: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    created_by_id: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)


class SectorDataQueryResponse(BaseModel):
    """Schema for sector data query results"""
    total_count: int
    limit: int
    offset: int
    results: List[SectorDataResponse]


# ===== Data Quality Rule Schemas =====


class DataQualityRuleBase(BaseModel):
    """Base data quality rule schema"""
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    data_type: Optional[str] = Field(None, max_length=100)
    rule_type: str = Field(..., min_length=1, max_length=50)
    rule_definition: Dict[str, Any]
    severity: str = Field(default="ERROR", pattern="^(ERROR|WARNING|INFO)$")
    is_active: bool = True
    use_ai_validation: bool = False
    ai_prompt_template: Optional[str] = None


class DataQualityRuleCreate(DataQualityRuleBase):
    """Schema for creating a data quality rule"""
    sector_id: Optional[int] = None


class DataQualityRuleUpdate(BaseModel):
    """Schema for updating a data quality rule"""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    rule_definition: Optional[Dict[str, Any]] = None
    severity: Optional[str] = Field(None, pattern="^(ERROR|WARNING|INFO)$")
    is_active: Optional[bool] = None
    use_ai_validation: Optional[bool] = None
    ai_prompt_template: Optional[str] = None


class DataQualityRuleResponse(DataQualityRuleBase):
    """Schema for data quality rule response"""
    id: int
    sector_id: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    created_by_id: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)


# ===== Data Ingestion Schemas =====


class DataIngestionRequest(BaseModel):
    """Schema for data ingestion request"""
    sector_id: int = Field(..., gt=0)
    data_type: str = Field(..., min_length=1, max_length=100)
    source_type: DataSourceType
    source_name: Optional[str] = Field(None, max_length=200)
    source_metadata: Optional[Dict[str, Any]] = None
    data: Any = Field(..., description="Raw data to ingest")
    auto_approve: bool = Field(
        default=False,
        description="Automatically approve if quality score is high"
    )


class DataIngestionResponse(BaseModel):
    """Schema for data ingestion response"""
    batch_id: str
    sector_id: int
    quality_status: DataQualityStatus
    quality_score: int
    total_records: int
    valid_records: int
    invalid_records: int
    quality_report: Dict[str, Any]
    message: str


class BatchApprovalRequest(BaseModel):
    """Schema for batch approval"""
    reason: Optional[str] = None


class BatchRejectionRequest(BaseModel):
    """Schema for batch rejection"""
    reason: str = Field(..., min_length=1)


# ===== Data Query Schemas =====


class SectorDataQuery(BaseModel):
    """Schema for querying sector data"""
    data_type: Optional[str] = None
    data_category: Optional[str] = None
    project_id: Optional[int] = None
    quality_status: Optional[DataQualityStatus] = None
    is_valid: Optional[bool] = None
    tags: Optional[List[str]] = None
    limit: int = Field(default=100, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)


# ===== Bulk Operation Schemas =====


class BulkDataIngestionRequest(BaseModel):
    """Schema for bulk data ingestion"""
    sector_id: int = Field(..., gt=0)
    data_type: str = Field(..., min_length=1, max_length=100)
    source_type: DataSourceType
    records: List[Dict[str, Any]] = Field(..., min_items=1)
    auto_approve: bool = False


class BulkDataIngestionResponse(BaseModel):
    """Schema for bulk data ingestion response"""
    batch_id: str
    total_records: int
    successful_records: int
    failed_records: int
    quality_score: int
    quality_status: DataQualityStatus


# ===== Statistics and Analytics Schemas =====


class SectorStatistics(BaseModel):
    """Schema for sector statistics"""
    sector_id: int
    sector_name: str
    sector_type: SectorType
    total_batches: int
    total_records: int
    valid_records: int
    invalid_records: int
    average_quality_score: float
    pending_review_count: int
    data_types: List[Dict[str, Any]]


class DataQualityMetrics(BaseModel):
    """Schema for data quality metrics"""
    total_batches: int
    passed_batches: int
    failed_batches: int
    needs_review_batches: int
    average_quality_score: float
    common_issues: List[Dict[str, Any]]
    quality_trend: List[Dict[str, Any]]


# ===== Data Transformation Schemas =====


class DataTransformationRule(BaseModel):
    """Schema for data transformation rule"""
    field: str
    transformation_type: str
    parameters: Optional[Dict[str, Any]] = None


class DataTransformationRequest(BaseModel):
    """Schema for data transformation request"""
    data: Dict[str, Any]
    transformation_rules: List[DataTransformationRule]


class FieldMappingRequest(BaseModel):
    """Schema for field mapping request"""
    data: Dict[str, Any]
    field_mapping: Dict[str, str]


# ===== Import/Export Schemas =====


class DataExportRequest(BaseModel):
    """Schema for data export request"""
    sector_id: int
    data_type: Optional[str] = None
    format: str = Field(default="json", pattern="^(json|csv|excel)$")
    filters: Optional[SectorDataQuery] = None


class DataExportResponse(BaseModel):
    """Schema for data export response"""
    file_url: Optional[str] = None
    file_data: Optional[str] = None
    format: str
    record_count: int
    generated_at: datetime

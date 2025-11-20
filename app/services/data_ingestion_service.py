"""
Data Ingestion Pipeline Service

This service handles the ingestion of data from various sources into sector-specific storage.
It orchestrates:
1. Data extraction from source
2. AI-powered quality validation
3. Data transformation and normalization
4. Sector routing
5. Storage in appropriate sector repositories
"""

import uuid
import json
import csv
import io
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.models.sector import (
    Sector,
    DataBatch,
    SectorData,
    DataSourceType,
    DataQualityStatus,
)
from app.services.ai_quality_service import AIDataQualityService, DataQualityReport

logger = logging.getLogger(__name__)


class DataIngestionPipeline:
    """Main data ingestion pipeline orchestrator"""

    def __init__(self, db: Session):
        self.db = db
        self.quality_service = AIDataQualityService(db)

    def ingest_data(
        self,
        data: Any,
        sector_id: int,
        source_type: DataSourceType,
        data_type: str,
        source_name: Optional[str] = None,
        source_metadata: Optional[Dict[str, Any]] = None,
        user_id: Optional[int] = None,
        auto_approve: bool = False,
    ) -> DataBatch:
        """
        Main ingestion pipeline

        Args:
            data: Raw data to ingest (can be list of dicts, CSV string, JSON, etc.)
            sector_id: Target sector ID
            source_type: Type of data source
            data_type: Type of data (e.g., "material_cost", "labor_hours")
            source_name: Name/identifier of the source
            source_metadata: Additional metadata about the source
            user_id: ID of user performing ingestion
            auto_approve: If True, automatically approve high-quality data

        Returns:
            DataBatch object with ingestion results
        """
        logger.info(f"Starting data ingestion for sector {sector_id}, type {data_type}")

        try:
            # 1. Parse and normalize input data
            records = self._parse_input_data(data, source_type)
            logger.info(f"Parsed {len(records)} records from source")

            # 2. Create data batch
            batch = self._create_data_batch(
                sector_id=sector_id,
                source_type=source_type,
                source_name=source_name,
                source_metadata=source_metadata,
                user_id=user_id,
                total_records=len(records),
            )

            # 3. Run AI quality validation
            batch.quality_status = DataQualityStatus.VALIDATING
            self.db.commit()

            quality_report, validated_records = self.quality_service.validate_batch(
                data_records=records,
                sector_id=sector_id,
                data_type=data_type,
            )

            # 4. Update batch with quality results
            batch.quality_score = quality_report.quality_score
            batch.quality_report = quality_report.to_dict()
            batch.valid_records = sum(
                1 for r in validated_records
                if r["quality_status"] == DataQualityStatus.PASSED
            )
            batch.invalid_records = sum(
                1 for r in validated_records
                if r["quality_status"] == DataQualityStatus.FAILED
            )

            # 5. Determine quality status
            if quality_report.quality_score >= 90 and quality_report.is_valid:
                batch.quality_status = DataQualityStatus.PASSED
                if auto_approve:
                    batch.quality_status = DataQualityStatus.APPROVED
            elif quality_report.is_valid:
                batch.quality_status = DataQualityStatus.NEEDS_REVIEW
            else:
                batch.quality_status = DataQualityStatus.FAILED

            logger.info(
                f"Quality validation complete: score={quality_report.quality_score}, "
                f"status={batch.quality_status}, valid={batch.valid_records}, "
                f"invalid={batch.invalid_records}"
            )

            # 6. Store validated records
            self._store_sector_data(
                batch=batch,
                validated_records=validated_records,
                sector_id=sector_id,
                data_type=data_type,
                user_id=user_id,
            )

            # 7. Mark as processed if approved
            if batch.quality_status == DataQualityStatus.APPROVED:
                batch.is_processed = True
                batch.processed_at = datetime.utcnow()

            self.db.commit()
            logger.info(f"Data ingestion complete for batch {batch.batch_id}")

            return batch

        except Exception as e:
            logger.error(f"Error during data ingestion: {str(e)}", exc_info=True)
            self.db.rollback()
            raise

    def _parse_input_data(
        self, data: Any, source_type: DataSourceType
    ) -> List[Dict[str, Any]]:
        """Parse input data based on source type"""

        if source_type == DataSourceType.JSON_API or source_type == DataSourceType.MANUAL_ENTRY:
            # Already in dict/list format
            if isinstance(data, list):
                return data
            elif isinstance(data, dict):
                return [data]
            elif isinstance(data, str):
                # Try to parse as JSON
                try:
                    parsed = json.loads(data)
                    return parsed if isinstance(parsed, list) else [parsed]
                except json.JSONDecodeError:
                    raise ValueError("Invalid JSON data")

        elif source_type == DataSourceType.CSV_UPLOAD:
            # Parse CSV
            if isinstance(data, str):
                return self._parse_csv_string(data)
            elif isinstance(data, bytes):
                return self._parse_csv_string(data.decode("utf-8"))
            else:
                raise ValueError("CSV data must be string or bytes")

        elif source_type == DataSourceType.XML_FEED:
            # Parse XML (simplified)
            return self._parse_xml(data)

        else:
            # For other types, assume it's already parsed
            if isinstance(data, list):
                return data
            return [data]

    def _parse_csv_string(self, csv_string: str) -> List[Dict[str, Any]]:
        """Parse CSV string into list of dictionaries"""
        records = []
        csv_file = io.StringIO(csv_string)
        reader = csv.DictReader(csv_file)

        for row in reader:
            # Convert empty strings to None
            record = {k: (v if v != "" else None) for k, v in row.items()}
            # Try to convert numeric strings to numbers
            record = self._auto_convert_types(record)
            records.append(record)

        return records

    def _parse_xml(self, xml_data: str) -> List[Dict[str, Any]]:
        """Parse XML data (simplified implementation)"""
        # In production, use xml.etree.ElementTree or lxml
        # This is a placeholder
        logger.warning("XML parsing not fully implemented")
        return []

    def _auto_convert_types(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """Automatically convert string values to appropriate types"""
        converted = {}

        for key, value in record.items():
            if value is None or not isinstance(value, str):
                converted[key] = value
                continue

            # Try to convert to number
            try:
                # Try int first
                if "." not in value:
                    converted[key] = int(value)
                else:
                    converted[key] = float(value)
            except ValueError:
                # Try boolean
                if value.lower() in ["true", "yes", "1"]:
                    converted[key] = True
                elif value.lower() in ["false", "no", "0"]:
                    converted[key] = False
                else:
                    # Keep as string
                    converted[key] = value

        return converted

    def _create_data_batch(
        self,
        sector_id: int,
        source_type: DataSourceType,
        source_name: Optional[str],
        source_metadata: Optional[Dict[str, Any]],
        user_id: Optional[int],
        total_records: int,
    ) -> DataBatch:
        """Create a new data batch record"""

        batch_id = f"BATCH-{uuid.uuid4().hex[:12].upper()}"

        batch = DataBatch(
            batch_id=batch_id,
            sector_id=sector_id,
            source_type=source_type,
            source_name=source_name or str(source_type),
            source_metadata=source_metadata or {},
            total_records=total_records,
            quality_status=DataQualityStatus.PENDING,
            uploaded_by_id=user_id,
        )

        self.db.add(batch)
        self.db.flush()  # Get the ID without committing

        return batch

    def _store_sector_data(
        self,
        batch: DataBatch,
        validated_records: List[Dict[str, Any]],
        sector_id: int,
        data_type: str,
        user_id: Optional[int],
    ):
        """Store validated records as sector data"""

        for record_data in validated_records:
            original_data = record_data["original_data"]
            quality_status = record_data["quality_status"]
            quality_issues = record_data["quality_issues"]
            quality_suggestions = record_data["quality_suggestions"]

            # Extract reference ID if present
            reference_id = original_data.get("reference_id") or original_data.get("id")

            # Extract tags if present
            tags = original_data.get("tags", [])
            if isinstance(tags, str):
                tags = [t.strip() for t in tags.split(",")]

            # Determine data category
            data_category = original_data.get("category") or self._infer_category(
                data_type, original_data
            )

            sector_data = SectorData(
                sector_id=sector_id,
                batch_id=batch.id,
                project_id=original_data.get("project_id"),
                data_type=data_type,
                data_category=data_category,
                data_payload=original_data,
                quality_status=quality_status,
                quality_issues=quality_issues if quality_issues else None,
                quality_suggestions=quality_suggestions if quality_suggestions else None,
                is_valid=(quality_status == DataQualityStatus.PASSED),
                reference_id=str(reference_id) if reference_id else None,
                tags=tags if tags else None,
                created_by_id=user_id,
            )

            self.db.add(sector_data)

    def _infer_category(self, data_type: str, data: Dict[str, Any]) -> Optional[str]:
        """Infer data category from data type and content"""
        # Simple category inference
        if "cost" in data_type.lower():
            return "financial"
        elif "material" in data_type.lower():
            return "materials"
        elif "labor" in data_type.lower():
            return "workforce"
        elif "equipment" in data_type.lower():
            return "equipment"
        elif "schedule" in data_type.lower():
            return "scheduling"
        else:
            return "general"

    def approve_batch(self, batch_id: str, user_id: int) -> DataBatch:
        """Approve a data batch and mark it as processed"""

        batch = (
            self.db.query(DataBatch)
            .filter(DataBatch.batch_id == batch_id)
            .first()
        )

        if not batch:
            raise ValueError(f"Batch {batch_id} not found")

        if batch.quality_status == DataQualityStatus.FAILED:
            raise ValueError("Cannot approve a failed batch")

        batch.quality_status = DataQualityStatus.APPROVED
        batch.is_processed = True
        batch.processed_at = datetime.utcnow()
        batch.reviewed_by_id = user_id
        batch.reviewed_at = datetime.utcnow()

        # Update all associated records
        self.db.query(SectorData).filter(
            SectorData.batch_id == batch.id
        ).update({
            "is_reviewed": True,
        })

        self.db.commit()
        logger.info(f"Batch {batch_id} approved by user {user_id}")

        return batch

    def reject_batch(self, batch_id: str, user_id: int, reason: str) -> DataBatch:
        """Reject a data batch"""

        batch = (
            self.db.query(DataBatch)
            .filter(DataBatch.batch_id == batch_id)
            .first()
        )

        if not batch:
            raise ValueError(f"Batch {batch_id} not found")

        batch.quality_status = DataQualityStatus.REJECTED
        batch.error_message = reason
        batch.reviewed_by_id = user_id
        batch.reviewed_at = datetime.utcnow()

        # Mark all associated records as invalid
        self.db.query(SectorData).filter(
            SectorData.batch_id == batch.id
        ).update({
            "is_valid": False,
            "is_reviewed": True,
        })

        self.db.commit()
        logger.info(f"Batch {batch_id} rejected by user {user_id}")

        return batch

    def get_batch_status(self, batch_id: str) -> Dict[str, Any]:
        """Get detailed status of a data batch"""

        batch = (
            self.db.query(DataBatch)
            .filter(DataBatch.batch_id == batch_id)
            .first()
        )

        if not batch:
            raise ValueError(f"Batch {batch_id} not found")

        return {
            "batch_id": batch.batch_id,
            "sector_id": batch.sector_id,
            "source_type": batch.source_type,
            "source_name": batch.source_name,
            "quality_status": batch.quality_status,
            "quality_score": batch.quality_score,
            "quality_report": batch.quality_report,
            "total_records": batch.total_records,
            "valid_records": batch.valid_records,
            "invalid_records": batch.invalid_records,
            "is_processed": batch.is_processed,
            "created_at": batch.created_at.isoformat(),
            "processed_at": batch.processed_at.isoformat() if batch.processed_at else None,
        }

    def query_sector_data(
        self,
        sector_id: int,
        data_type: Optional[str] = None,
        data_category: Optional[str] = None,
        project_id: Optional[int] = None,
        quality_status: Optional[DataQualityStatus] = None,
        is_valid: Optional[bool] = None,
        tags: Optional[List[str]] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> Dict[str, Any]:
        """
        Query sector data with various filters

        Returns paginated results with metadata
        """

        query = self.db.query(SectorData).filter(SectorData.sector_id == sector_id)

        # Apply filters
        if data_type:
            query = query.filter(SectorData.data_type == data_type)

        if data_category:
            query = query.filter(SectorData.data_category == data_category)

        if project_id:
            query = query.filter(SectorData.project_id == project_id)

        if quality_status:
            query = query.filter(SectorData.quality_status == quality_status)

        if is_valid is not None:
            query = query.filter(SectorData.is_valid == is_valid)

        if tags:
            # JSON array containment check (PostgreSQL specific)
            for tag in tags:
                query = query.filter(SectorData.tags.contains([tag]))

        # Get total count
        total_count = query.count()

        # Apply pagination
        results = query.order_by(SectorData.created_at.desc()).limit(limit).offset(offset).all()

        return {
            "total_count": total_count,
            "limit": limit,
            "offset": offset,
            "results": [
                {
                    "id": r.id,
                    "data_type": r.data_type,
                    "data_category": r.data_category,
                    "data_payload": r.data_payload,
                    "quality_status": r.quality_status,
                    "quality_score": r.data_batch.quality_score if r.data_batch else None,
                    "is_valid": r.is_valid,
                    "reference_id": r.reference_id,
                    "tags": r.tags,
                    "created_at": r.created_at.isoformat(),
                }
                for r in results
            ],
        }


class DataTransformationService:
    """Service for transforming and normalizing data"""

    @staticmethod
    def transform_for_sector(
        data: Dict[str, Any],
        sector_id: int,
        transformation_rules: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Transform data according to sector-specific rules

        Args:
            data: Input data
            sector_id: Target sector
            transformation_rules: Custom transformation rules

        Returns:
            Transformed data
        """
        transformed = data.copy()

        if transformation_rules:
            for field, rule in transformation_rules.items():
                if field in transformed:
                    transformed[field] = DataTransformationService._apply_transformation(
                        transformed[field], rule
                    )

        return transformed

    @staticmethod
    def _apply_transformation(value: Any, rule: Dict[str, Any]) -> Any:
        """Apply a transformation rule to a value"""
        rule_type = rule.get("type")

        if rule_type == "uppercase":
            return value.upper() if isinstance(value, str) else value

        elif rule_type == "lowercase":
            return value.lower() if isinstance(value, str) else value

        elif rule_type == "multiply":
            factor = rule.get("factor", 1)
            return value * factor if isinstance(value, (int, float)) else value

        elif rule_type == "round":
            decimals = rule.get("decimals", 2)
            return round(value, decimals) if isinstance(value, (int, float)) else value

        elif rule_type == "map":
            mapping = rule.get("mapping", {})
            return mapping.get(value, value)

        else:
            return value

    @staticmethod
    def normalize_field_names(data: Dict[str, Any], field_mapping: Dict[str, str]) -> Dict[str, Any]:
        """Normalize field names according to mapping"""
        normalized = {}

        for old_name, new_name in field_mapping.items():
            if old_name in data:
                normalized[new_name] = data[old_name]

        # Keep unmapped fields
        for key, value in data.items():
            if key not in field_mapping:
                normalized[key] = value

        return normalized

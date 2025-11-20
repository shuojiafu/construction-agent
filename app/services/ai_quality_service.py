"""
AI-Powered Data Quality Service

This service uses AI to validate data quality before ingestion into sector-specific storage.
It performs comprehensive checks including:
- Completeness validation
- Format and type checking
- Consistency analysis
- Anomaly detection
- Business rule validation
- AI-powered contextual validation
"""

import json
import re
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, date
from decimal import Decimal
import logging

from sqlalchemy.orm import Session

from app.models.sector import (
    DataQualityRule,
    DataQualityStatus,
    SectorType,
    Sector,
)

logger = logging.getLogger(__name__)


class ValidationIssue:
    """Represents a data quality issue found during validation"""

    def __init__(
        self,
        field: str,
        issue_type: str,
        severity: str,
        message: str,
        current_value: Any = None,
        suggested_value: Any = None,
        rule_id: Optional[int] = None,
    ):
        self.field = field
        self.issue_type = issue_type
        self.severity = severity
        self.message = message
        self.current_value = current_value
        self.suggested_value = suggested_value
        self.rule_id = rule_id

    def to_dict(self) -> Dict[str, Any]:
        return {
            "field": self.field,
            "issue_type": self.issue_type,
            "severity": self.severity,
            "message": self.message,
            "current_value": str(self.current_value) if self.current_value is not None else None,
            "suggested_value": str(self.suggested_value) if self.suggested_value is not None else None,
            "rule_id": self.rule_id,
        }


class DataQualityReport:
    """Comprehensive data quality report"""

    def __init__(self):
        self.issues: List[ValidationIssue] = []
        self.warnings: List[ValidationIssue] = []
        self.info: List[ValidationIssue] = []
        self.ai_insights: List[Dict[str, Any]] = []
        self.quality_score: int = 100
        self.is_valid: bool = True
        self.validation_timestamp: datetime = datetime.utcnow()

    def add_issue(self, issue: ValidationIssue):
        """Add a validation issue"""
        if issue.severity == "ERROR":
            self.issues.append(issue)
            self.is_valid = False
            self.quality_score = max(0, self.quality_score - 10)
        elif issue.severity == "WARNING":
            self.warnings.append(issue)
            self.quality_score = max(0, self.quality_score - 5)
        else:  # INFO
            self.info.append(issue)
            self.quality_score = max(0, self.quality_score - 2)

    def add_ai_insight(self, insight: Dict[str, Any]):
        """Add AI-generated insight"""
        self.ai_insights.append(insight)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "is_valid": self.is_valid,
            "quality_score": self.quality_score,
            "validation_timestamp": self.validation_timestamp.isoformat(),
            "error_count": len(self.issues),
            "warning_count": len(self.warnings),
            "info_count": len(self.info),
            "issues": [issue.to_dict() for issue in self.issues],
            "warnings": [issue.to_dict() for issue in self.warnings],
            "info": [issue.to_dict() for issue in self.info],
            "ai_insights": self.ai_insights,
        }


class AIDataQualityService:
    """AI-powered data quality validation service"""

    def __init__(self, db: Session):
        self.db = db

    def validate_batch(
        self,
        data_records: List[Dict[str, Any]],
        sector_id: int,
        data_type: str,
    ) -> Tuple[DataQualityReport, List[Dict[str, Any]]]:
        """
        Validate a batch of data records

        Args:
            data_records: List of data records to validate
            sector_id: ID of the sector
            data_type: Type of data being validated

        Returns:
            Tuple of (DataQualityReport, list of validated records with quality metadata)
        """
        logger.info(f"Starting validation for {len(data_records)} records in sector {sector_id}")

        # Get sector and validation rules
        sector = self.db.query(Sector).filter(Sector.id == sector_id).first()
        if not sector:
            raise ValueError(f"Sector {sector_id} not found")

        rules = self._get_validation_rules(sector_id, data_type)

        overall_report = DataQualityReport()
        validated_records = []

        for idx, record in enumerate(data_records):
            record_report = self._validate_record(record, sector, data_type, rules)

            # Add record-level issues to overall report
            overall_report.issues.extend(record_report.issues)
            overall_report.warnings.extend(record_report.warnings)
            overall_report.info.extend(record_report.info)

            # Update overall quality score (weighted average)
            overall_report.quality_score = (
                overall_report.quality_score * idx + record_report.quality_score
            ) // (idx + 1)

            # Mark overall validity
            if not record_report.is_valid:
                overall_report.is_valid = False

            # Attach quality metadata to record
            validated_record = {
                "original_data": record,
                "quality_status": DataQualityStatus.PASSED if record_report.is_valid else DataQualityStatus.FAILED,
                "quality_score": record_report.quality_score,
                "quality_issues": [issue.to_dict() for issue in record_report.issues],
                "quality_suggestions": self._generate_suggestions(record, record_report),
            }
            validated_records.append(validated_record)

        # Run AI-powered batch-level validation
        self._run_ai_batch_validation(data_records, sector, overall_report)

        logger.info(
            f"Validation complete. Quality score: {overall_report.quality_score}, "
            f"Valid: {overall_report.is_valid}, "
            f"Errors: {len(overall_report.issues)}, "
            f"Warnings: {len(overall_report.warnings)}"
        )

        return overall_report, validated_records

    def _validate_record(
        self,
        record: Dict[str, Any],
        sector: Sector,
        data_type: str,
        rules: List[DataQualityRule],
    ) -> DataQualityReport:
        """Validate a single data record"""
        report = DataQualityReport()

        # 1. Schema validation
        if sector.data_schema:
            self._validate_schema(record, sector.data_schema, report)

        # 2. Apply validation rules
        for rule in rules:
            self._apply_rule(record, rule, report)

        # 3. Basic data quality checks
        self._check_completeness(record, report)
        self._check_data_types(record, report)
        self._check_formats(record, sector.sector_type, report)

        # 4. Sector-specific validation
        self._validate_sector_specific(record, sector.sector_type, data_type, report)

        return report

    def _get_validation_rules(self, sector_id: int, data_type: str) -> List[DataQualityRule]:
        """Get applicable validation rules"""
        # Get sector-specific rules
        sector_rules = (
            self.db.query(DataQualityRule)
            .filter(
                DataQualityRule.sector_id == sector_id,
                DataQualityRule.data_type == data_type,
                DataQualityRule.is_active == True,
            )
            .all()
        )

        # Get global rules
        global_rules = (
            self.db.query(DataQualityRule)
            .filter(
                DataQualityRule.sector_id.is_(None),
                DataQualityRule.data_type == data_type,
                DataQualityRule.is_active == True,
            )
            .all()
        )

        return sector_rules + global_rules

    def _validate_schema(
        self, record: Dict[str, Any], schema: Dict[str, Any], report: DataQualityReport
    ):
        """Validate record against JSON schema"""
        required_fields = schema.get("required", [])
        field_definitions = schema.get("properties", {})

        for field in required_fields:
            if field not in record or record[field] is None:
                report.add_issue(
                    ValidationIssue(
                        field=field,
                        issue_type="missing_required_field",
                        severity="ERROR",
                        message=f"Required field '{field}' is missing",
                    )
                )

        # Validate field types and constraints
        for field, value in record.items():
            if field in field_definitions:
                field_def = field_definitions[field]
                self._validate_field_definition(field, value, field_def, report)

    def _validate_field_definition(
        self, field: str, value: Any, field_def: Dict[str, Any], report: DataQualityReport
    ):
        """Validate a field against its definition"""
        expected_type = field_def.get("type")

        # Type validation
        if expected_type == "string" and not isinstance(value, str):
            report.add_issue(
                ValidationIssue(
                    field=field,
                    issue_type="type_mismatch",
                    severity="ERROR",
                    message=f"Field '{field}' should be a string",
                    current_value=value,
                )
            )
        elif expected_type == "number" and not isinstance(value, (int, float, Decimal)):
            report.add_issue(
                ValidationIssue(
                    field=field,
                    issue_type="type_mismatch",
                    severity="ERROR",
                    message=f"Field '{field}' should be a number",
                    current_value=value,
                )
            )

        # Range validation
        if "minimum" in field_def and isinstance(value, (int, float, Decimal)):
            if value < field_def["minimum"]:
                report.add_issue(
                    ValidationIssue(
                        field=field,
                        issue_type="out_of_range",
                        severity="ERROR",
                        message=f"Field '{field}' value {value} is below minimum {field_def['minimum']}",
                        current_value=value,
                    )
                )

        if "maximum" in field_def and isinstance(value, (int, float, Decimal)):
            if value > field_def["maximum"]:
                report.add_issue(
                    ValidationIssue(
                        field=field,
                        issue_type="out_of_range",
                        severity="ERROR",
                        message=f"Field '{field}' value {value} exceeds maximum {field_def['maximum']}",
                        current_value=value,
                    )
                )

        # Pattern validation
        if "pattern" in field_def and isinstance(value, str):
            if not re.match(field_def["pattern"], value):
                report.add_issue(
                    ValidationIssue(
                        field=field,
                        issue_type="format_invalid",
                        severity="WARNING",
                        message=f"Field '{field}' does not match expected pattern",
                        current_value=value,
                    )
                )

    def _apply_rule(
        self, record: Dict[str, Any], rule: DataQualityRule, report: DataQualityReport
    ):
        """Apply a validation rule to a record"""
        rule_def = rule.rule_definition

        if rule.rule_type == "completeness":
            self._apply_completeness_rule(record, rule_def, rule, report)
        elif rule.rule_type == "format":
            self._apply_format_rule(record, rule_def, rule, report)
        elif rule.rule_type == "range":
            self._apply_range_rule(record, rule_def, rule, report)
        elif rule.rule_type == "consistency":
            self._apply_consistency_rule(record, rule_def, rule, report)
        elif rule.rule_type == "custom":
            self._apply_custom_rule(record, rule_def, rule, report)

    def _apply_completeness_rule(
        self,
        record: Dict[str, Any],
        rule_def: Dict[str, Any],
        rule: DataQualityRule,
        report: DataQualityReport,
    ):
        """Check if required fields are complete"""
        fields = rule_def.get("fields", [])
        for field in fields:
            if field not in record or record[field] is None or record[field] == "":
                report.add_issue(
                    ValidationIssue(
                        field=field,
                        issue_type="incomplete",
                        severity=rule.severity,
                        message=rule_def.get("message", f"Field '{field}' is incomplete"),
                        rule_id=rule.id,
                    )
                )

    def _apply_format_rule(
        self,
        record: Dict[str, Any],
        rule_def: Dict[str, Any],
        rule: DataQualityRule,
        report: DataQualityReport,
    ):
        """Validate field formats"""
        field = rule_def.get("field")
        pattern = rule_def.get("pattern")

        if field in record and record[field]:
            value = str(record[field])
            if not re.match(pattern, value):
                report.add_issue(
                    ValidationIssue(
                        field=field,
                        issue_type="format_invalid",
                        severity=rule.severity,
                        message=rule_def.get("message", f"Field '{field}' has invalid format"),
                        current_value=value,
                        rule_id=rule.id,
                    )
                )

    def _apply_range_rule(
        self,
        record: Dict[str, Any],
        rule_def: Dict[str, Any],
        rule: DataQualityRule,
        report: DataQualityReport,
    ):
        """Validate numeric ranges"""
        field = rule_def.get("field")
        min_value = rule_def.get("min")
        max_value = rule_def.get("max")

        if field in record and record[field] is not None:
            value = record[field]
            if min_value is not None and value < min_value:
                report.add_issue(
                    ValidationIssue(
                        field=field,
                        issue_type="out_of_range",
                        severity=rule.severity,
                        message=f"Field '{field}' value {value} is below minimum {min_value}",
                        current_value=value,
                        rule_id=rule.id,
                    )
                )
            if max_value is not None and value > max_value:
                report.add_issue(
                    ValidationIssue(
                        field=field,
                        issue_type="out_of_range",
                        severity=rule.severity,
                        message=f"Field '{field}' value {value} exceeds maximum {max_value}",
                        current_value=value,
                        rule_id=rule.id,
                    )
                )

    def _apply_consistency_rule(
        self,
        record: Dict[str, Any],
        rule_def: Dict[str, Any],
        rule: DataQualityRule,
        report: DataQualityReport,
    ):
        """Check consistency between fields"""
        field1 = rule_def.get("field1")
        field2 = rule_def.get("field2")
        operator = rule_def.get("operator", "==")

        if field1 in record and field2 in record:
            val1 = record[field1]
            val2 = record[field2]

            is_consistent = self._check_consistency(val1, val2, operator)

            if not is_consistent:
                report.add_issue(
                    ValidationIssue(
                        field=f"{field1},{field2}",
                        issue_type="inconsistent",
                        severity=rule.severity,
                        message=rule_def.get(
                            "message", f"Fields '{field1}' and '{field2}' are inconsistent"
                        ),
                        rule_id=rule.id,
                    )
                )

    def _apply_custom_rule(
        self,
        record: Dict[str, Any],
        rule_def: Dict[str, Any],
        rule: DataQualityRule,
        report: DataQualityReport,
    ):
        """Apply custom validation logic"""
        # This can be extended with custom Python code evaluation
        # For now, we'll just log that custom rules need implementation
        logger.warning(f"Custom rule {rule.id} requires manual implementation")

    def _check_consistency(self, val1: Any, val2: Any, operator: str) -> bool:
        """Check consistency between two values based on operator"""
        try:
            if operator == "==":
                return val1 == val2
            elif operator == "!=":
                return val1 != val2
            elif operator == "<":
                return val1 < val2
            elif operator == "<=":
                return val1 <= val2
            elif operator == ">":
                return val1 > val2
            elif operator == ">=":
                return val1 >= val2
            else:
                return True
        except Exception:
            return True

    def _check_completeness(self, record: Dict[str, Any], report: DataQualityReport):
        """Check for missing or empty fields"""
        for field, value in record.items():
            if value is None or value == "":
                report.add_issue(
                    ValidationIssue(
                        field=field,
                        issue_type="empty_field",
                        severity="WARNING",
                        message=f"Field '{field}' is empty",
                    )
                )

    def _check_data_types(self, record: Dict[str, Any], report: DataQualityReport):
        """Infer and check data types"""
        for field, value in record.items():
            if value is None:
                continue

            # Check for common data quality issues
            if isinstance(value, str):
                # Check for placeholder values
                if value.lower() in ["null", "none", "n/a", "na", "unknown", "tbd"]:
                    report.add_issue(
                        ValidationIssue(
                            field=field,
                            issue_type="placeholder_value",
                            severity="WARNING",
                            message=f"Field '{field}' contains placeholder value: {value}",
                            current_value=value,
                        )
                    )

    def _check_formats(
        self, record: Dict[str, Any], sector_type: SectorType, report: DataQualityReport
    ):
        """Check common format patterns"""
        for field, value in record.items():
            if not isinstance(value, str) or not value:
                continue

            # Email validation
            if "email" in field.lower():
                email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
                if not re.match(email_pattern, value):
                    report.add_issue(
                        ValidationIssue(
                            field=field,
                            issue_type="invalid_email",
                            severity="ERROR",
                            message=f"Field '{field}' has invalid email format",
                            current_value=value,
                        )
                    )

            # Phone validation
            if "phone" in field.lower():
                # Basic phone validation (can be enhanced)
                phone_pattern = r"^\+?[\d\s\-\(\)]{10,}$"
                if not re.match(phone_pattern, value):
                    report.add_issue(
                        ValidationIssue(
                            field=field,
                            issue_type="invalid_phone",
                            severity="WARNING",
                            message=f"Field '{field}' may have invalid phone format",
                            current_value=value,
                        )
                    )

            # URL validation
            if "url" in field.lower() or "website" in field.lower():
                url_pattern = r"^https?://[^\s]+$"
                if not re.match(url_pattern, value):
                    report.add_issue(
                        ValidationIssue(
                            field=field,
                            issue_type="invalid_url",
                            severity="WARNING",
                            message=f"Field '{field}' has invalid URL format",
                            current_value=value,
                        )
                    )

    def _validate_sector_specific(
        self, record: Dict[str, Any], sector_type: SectorType, data_type: str, report: DataQualityReport
    ):
        """Apply sector-specific validation logic"""

        if sector_type == SectorType.RESIDENTIAL:
            self._validate_residential(record, data_type, report)
        elif sector_type == SectorType.COMMERCIAL:
            self._validate_commercial(record, data_type, report)
        elif sector_type == SectorType.INFRASTRUCTURE:
            self._validate_infrastructure(record, data_type, report)
        # Add more sector-specific validations as needed

    def _validate_residential(
        self, record: Dict[str, Any], data_type: str, report: DataQualityReport
    ):
        """Residential sector-specific validation"""
        if data_type == "property_data":
            # Example: Validate bedrooms/bathrooms are reasonable
            if "bedrooms" in record and record["bedrooms"] is not None:
                if record["bedrooms"] < 0 or record["bedrooms"] > 20:
                    report.add_issue(
                        ValidationIssue(
                            field="bedrooms",
                            issue_type="unreasonable_value",
                            severity="WARNING",
                            message="Bedroom count seems unreasonable",
                            current_value=record["bedrooms"],
                        )
                    )

    def _validate_commercial(
        self, record: Dict[str, Any], data_type: str, report: DataQualityReport
    ):
        """Commercial sector-specific validation"""
        if data_type == "lease_data":
            # Example: Validate lease terms
            if "lease_term_months" in record and record["lease_term_months"] is not None:
                if record["lease_term_months"] < 1 or record["lease_term_months"] > 360:
                    report.add_issue(
                        ValidationIssue(
                            field="lease_term_months",
                            issue_type="unreasonable_value",
                            severity="WARNING",
                            message="Lease term seems unreasonable",
                            current_value=record["lease_term_months"],
                        )
                    )

    def _validate_infrastructure(
        self, record: Dict[str, Any], data_type: str, report: DataQualityReport
    ):
        """Infrastructure sector-specific validation"""
        if data_type == "material_data":
            # Example: Validate material quantities
            if "quantity" in record and record["quantity"] is not None:
                if record["quantity"] < 0:
                    report.add_issue(
                        ValidationIssue(
                            field="quantity",
                            issue_type="negative_quantity",
                            severity="ERROR",
                            message="Quantity cannot be negative",
                            current_value=record["quantity"],
                        )
                    )

    def _run_ai_batch_validation(
        self, data_records: List[Dict[str, Any]], sector: Sector, report: DataQualityReport
    ):
        """
        Run AI-powered batch-level validation

        This can detect patterns, anomalies, and inconsistencies across records
        that rule-based validation might miss.
        """
        # Example AI insights (in production, this would call an actual AI model)

        # 1. Check for duplicate records
        unique_keys = set()
        duplicates = []
        for idx, record in enumerate(data_records):
            # Create a simple key from record (improve this based on actual data)
            key = json.dumps(record, sort_keys=True)
            if key in unique_keys:
                duplicates.append(idx)
            unique_keys.add(key)

        if duplicates:
            report.add_ai_insight({
                "type": "duplicate_detection",
                "severity": "WARNING",
                "message": f"Found {len(duplicates)} potential duplicate records",
                "affected_records": duplicates,
            })

        # 2. Statistical outlier detection
        numeric_fields = self._get_numeric_fields(data_records)
        for field in numeric_fields:
            outliers = self._detect_outliers(data_records, field)
            if outliers:
                report.add_ai_insight({
                    "type": "statistical_outlier",
                    "field": field,
                    "severity": "INFO",
                    "message": f"Detected {len(outliers)} statistical outliers in field '{field}'",
                    "affected_records": outliers,
                })

        # 3. Pattern consistency check
        pattern_issues = self._check_pattern_consistency(data_records)
        if pattern_issues:
            report.add_ai_insight({
                "type": "pattern_inconsistency",
                "severity": "INFO",
                "message": "Detected inconsistent patterns in data",
                "details": pattern_issues,
            })

    def _get_numeric_fields(self, data_records: List[Dict[str, Any]]) -> List[str]:
        """Extract numeric fields from records"""
        if not data_records:
            return []

        numeric_fields = []
        sample_record = data_records[0]

        for field, value in sample_record.items():
            if isinstance(value, (int, float, Decimal)) and value is not None:
                numeric_fields.append(field)

        return numeric_fields

    def _detect_outliers(
        self, data_records: List[Dict[str, Any]], field: str
    ) -> List[int]:
        """Simple outlier detection using IQR method"""
        values = []
        indices = []

        for idx, record in enumerate(data_records):
            if field in record and record[field] is not None:
                try:
                    values.append(float(record[field]))
                    indices.append(idx)
                except (ValueError, TypeError):
                    continue

        if len(values) < 4:
            return []

        # Calculate IQR
        sorted_values = sorted(values)
        q1_idx = len(sorted_values) // 4
        q3_idx = 3 * len(sorted_values) // 4
        q1 = sorted_values[q1_idx]
        q3 = sorted_values[q3_idx]
        iqr = q3 - q1

        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr

        outliers = []
        for idx, value in zip(indices, values):
            if value < lower_bound or value > upper_bound:
                outliers.append(idx)

        return outliers

    def _check_pattern_consistency(
        self, data_records: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Check for pattern consistency across records"""
        issues = []

        # Check if string fields have consistent formats
        string_fields = self._get_string_fields(data_records)

        for field in string_fields:
            formats = set()
            for record in data_records:
                if field in record and record[field]:
                    # Simple pattern detection (can be enhanced)
                    pattern = self._infer_pattern(str(record[field]))
                    formats.add(pattern)

            if len(formats) > 1:
                issues.append({
                    "field": field,
                    "message": f"Field '{field}' has {len(formats)} different format patterns",
                    "patterns": list(formats),
                })

        return issues

    def _get_string_fields(self, data_records: List[Dict[str, Any]]) -> List[str]:
        """Extract string fields from records"""
        if not data_records:
            return []

        string_fields = []
        sample_record = data_records[0]

        for field, value in sample_record.items():
            if isinstance(value, str):
                string_fields.append(field)

        return string_fields

    def _infer_pattern(self, value: str) -> str:
        """Infer a simple pattern from a string value"""
        if not value:
            return "empty"

        # Replace digits with 'N', letters with 'A', and keep special chars
        pattern = ""
        for char in value:
            if char.isdigit():
                pattern += "N"
            elif char.isalpha():
                pattern += "A"
            else:
                pattern += char

        return pattern

    def _generate_suggestions(
        self, record: Dict[str, Any], report: DataQualityReport
    ) -> List[Dict[str, Any]]:
        """Generate AI-powered suggestions for fixing issues"""
        suggestions = []

        for issue in report.issues + report.warnings:
            suggestion = {
                "field": issue.field,
                "issue": issue.message,
                "current_value": issue.current_value,
            }

            # Generate specific suggestions based on issue type
            if issue.issue_type == "missing_required_field":
                suggestion["action"] = "Provide a value for this required field"

            elif issue.issue_type == "invalid_email":
                suggestion["action"] = "Correct email format (e.g., user@example.com)"

            elif issue.issue_type == "out_of_range":
                suggestion["action"] = "Adjust value to fall within acceptable range"

            elif issue.issue_type == "placeholder_value":
                suggestion["action"] = "Replace placeholder with actual data"

            elif issue.suggested_value:
                suggestion["suggested_value"] = issue.suggested_value
                suggestion["action"] = "Consider using the suggested value"

            else:
                suggestion["action"] = "Review and correct this field"

            suggestions.append(suggestion)

        return suggestions

"""
Data Ingestion Examples

This file contains examples of how to use the multi-sector data ingestion
and AI quality validation features.
"""

import json
from typing import Dict, Any, List


# ===== Example 1: Residential Sector - Property Data =====

def residential_property_data_example():
    """Example of ingesting residential property data"""

    # Sample residential property data
    property_data = [
        {
            "project_id": 1,
            "property_address": "123 Main Street",
            "city": "Springfield",
            "state": "IL",
            "zip_code": "62701",
            "bedrooms": 3,
            "bathrooms": 2.5,
            "square_feet": 2100,
            "lot_size": 0.25,
            "year_built": 2020,
            "property_type": "Single Family",
            "sale_price": 350000,
            "estimated_value": 360000,
        },
        {
            "project_id": 1,
            "property_address": "456 Oak Avenue",
            "city": "Springfield",
            "state": "IL",
            "zip_code": "62702",
            "bedrooms": 4,
            "bathrooms": 3,
            "square_feet": 2800,
            "lot_size": 0.33,
            "year_built": 2021,
            "property_type": "Single Family",
            "sale_price": 425000,
            "estimated_value": 430000,
        },
    ]

    # API request payload
    ingestion_request = {
        "sector_id": 1,  # Residential sector
        "data_type": "property_data",
        "source_type": "CSV_UPLOAD",
        "source_name": "Property Listings Q1 2024",
        "source_metadata": {
            "uploaded_by": "Real Estate Team",
            "file_name": "residential_properties_q1.csv",
            "quarter": "Q1",
            "year": 2024,
        },
        "data": property_data,
        "auto_approve": False,  # Require manual review
    }

    return ingestion_request


# ===== Example 2: Commercial Sector - Lease Data =====

def commercial_lease_data_example():
    """Example of ingesting commercial lease data"""

    lease_data = [
        {
            "project_id": 5,
            "property_name": "Downtown Office Tower",
            "tenant_name": "Tech Startup Inc",
            "suite_number": "1200",
            "square_feet": 5000,
            "lease_start_date": "2024-01-01",
            "lease_end_date": "2029-12-31",
            "lease_term_months": 72,
            "monthly_rent": 15000,
            "annual_escalation": 3.0,
            "security_deposit": 30000,
            "tenant_improvement_allowance": 50000,
            "lease_type": "Full Service",
        },
        {
            "project_id": 5,
            "property_name": "Downtown Office Tower",
            "tenant_name": "Marketing Agency LLC",
            "suite_number": "1500",
            "square_feet": 3500,
            "lease_start_date": "2024-03-01",
            "lease_end_date": "2027-02-28",
            "lease_term_months": 36,
            "monthly_rent": 10500,
            "annual_escalation": 2.5,
            "security_deposit": 21000,
            "tenant_improvement_allowance": 35000,
            "lease_type": "Modified Gross",
        },
    ]

    ingestion_request = {
        "sector_id": 2,  # Commercial sector
        "data_type": "lease_data",
        "source_type": "JSON_API",
        "source_name": "Property Management System",
        "source_metadata": {
            "api_endpoint": "https://pms.example.com/api/leases",
            "sync_date": "2024-01-15",
        },
        "data": lease_data,
        "auto_approve": True,  # Auto-approve high quality data
    }

    return ingestion_request


# ===== Example 3: Infrastructure Sector - Material Costs =====

def infrastructure_material_cost_example():
    """Example of ingesting infrastructure material cost data"""

    material_costs = [
        {
            "project_id": 10,
            "material_type": "Concrete",
            "material_grade": "4000 PSI",
            "unit_of_measure": "cubic_yard",
            "quantity": 500,
            "unit_cost": 125.00,
            "total_cost": 62500.00,
            "supplier": "ABC Concrete Supply",
            "delivery_date": "2024-02-01",
            "location": "Site A",
        },
        {
            "project_id": 10,
            "material_type": "Rebar",
            "material_grade": "#4 Grade 60",
            "unit_of_measure": "ton",
            "quantity": 25,
            "unit_cost": 850.00,
            "total_cost": 21250.00,
            "supplier": "Steel Distributors Inc",
            "delivery_date": "2024-02-05",
            "location": "Site A",
        },
        {
            "project_id": 10,
            "material_type": "Asphalt",
            "material_grade": "Type SP-12.5",
            "unit_of_measure": "ton",
            "quantity": 200,
            "unit_cost": 95.00,
            "total_cost": 19000.00,
            "supplier": "Paving Materials Co",
            "delivery_date": "2024-02-10",
            "location": "Site B",
        },
    ]

    ingestion_request = {
        "sector_id": 3,  # Infrastructure sector
        "data_type": "material_cost",
        "source_type": "MANUAL_ENTRY",
        "source_name": "Project Procurement Team",
        "source_metadata": {
            "project_phase": "Foundation",
            "cost_code": "03-1000",
        },
        "data": material_costs,
        "auto_approve": False,
    }

    return ingestion_request


# ===== Example 4: CSV Upload Format =====

def csv_upload_example():
    """Example of CSV format for data upload"""

    # CSV data as string
    csv_data = """property_address,city,state,zip_code,bedrooms,bathrooms,square_feet,sale_price
123 Main Street,Springfield,IL,62701,3,2.5,2100,350000
456 Oak Avenue,Springfield,IL,62702,4,3,2800,425000
789 Pine Road,Springfield,IL,62703,2,2,1600,275000"""

    ingestion_request = {
        "sector_id": 1,
        "data_type": "property_data",
        "source_type": "CSV_UPLOAD",
        "source_name": "Bulk Property Import",
        "data": csv_data,
        "auto_approve": False,
    }

    return ingestion_request


# ===== Example 5: Creating a Sector =====

def create_sector_example():
    """Example of creating a new sector"""

    # Define data schema for residential sector
    residential_schema = {
        "required": ["property_address", "city", "state", "bedrooms", "bathrooms"],
        "properties": {
            "property_address": {"type": "string", "minLength": 5},
            "city": {"type": "string", "minLength": 2},
            "state": {"type": "string", "pattern": "^[A-Z]{2}$"},
            "zip_code": {"type": "string", "pattern": "^\\d{5}(-\\d{4})?$"},
            "bedrooms": {"type": "number", "minimum": 0, "maximum": 20},
            "bathrooms": {"type": "number", "minimum": 0, "maximum": 15},
            "square_feet": {"type": "number", "minimum": 100, "maximum": 50000},
            "sale_price": {"type": "number", "minimum": 0},
        },
    }

    # Define custom validation rules
    validation_rules = {
        "price_per_sqft_check": {
            "type": "range",
            "field": "price_per_sqft",
            "min": 50,
            "max": 1000,
            "warning": "Price per square foot outside typical range",
        },
    }

    # Access controls
    access_controls = {
        "read": ["PROJECT_MANAGER", "OWNER", "VIEWER"],
        "write": ["PROJECT_MANAGER", "OWNER"],
        "approve": ["OWNER"],
    }

    sector_request = {
        "name": "Residential Development",
        "sector_type": "RESIDENTIAL",
        "description": "Residential real estate development projects",
        "is_active": True,
        "data_schema": residential_schema,
        "validation_rules": validation_rules,
        "access_controls": access_controls,
    }

    return sector_request


# ===== Example 6: Creating Data Quality Rules =====

def data_quality_rule_examples():
    """Examples of creating data quality validation rules"""

    rules = []

    # Rule 1: Completeness check for addresses
    rules.append({
        "name": "Complete Address Required",
        "description": "Ensure all address fields are complete",
        "sector_id": 1,  # Residential sector
        "data_type": "property_data",
        "rule_type": "completeness",
        "rule_definition": {
            "fields": ["property_address", "city", "state", "zip_code"],
            "message": "Complete address is required for all properties",
        },
        "severity": "ERROR",
        "is_active": True,
    })

    # Rule 2: Format validation for phone numbers
    rules.append({
        "name": "Valid Phone Format",
        "description": "Phone numbers must be in valid format",
        "sector_id": None,  # Global rule
        "data_type": None,  # Applies to all data types
        "rule_type": "format",
        "rule_definition": {
            "field": "phone",
            "pattern": r"^\+?1?\d{10,15}$",
            "message": "Phone number must be 10-15 digits",
        },
        "severity": "WARNING",
        "is_active": True,
    })

    # Rule 3: Range validation for costs
    rules.append({
        "name": "Reasonable Material Cost",
        "description": "Material costs should be within reasonable range",
        "sector_id": 3,  # Infrastructure sector
        "data_type": "material_cost",
        "rule_type": "range",
        "rule_definition": {
            "field": "unit_cost",
            "min": 1,
            "max": 10000,
            "message": "Unit cost seems unusually high or low",
        },
        "severity": "WARNING",
        "is_active": True,
    })

    # Rule 4: Consistency check
    rules.append({
        "name": "Total Cost Consistency",
        "description": "Total cost should equal quantity * unit cost",
        "sector_id": 3,  # Infrastructure sector
        "data_type": "material_cost",
        "rule_type": "consistency",
        "rule_definition": {
            "field1": "total_cost",
            "field2": "calculated_cost",  # This would be computed as quantity * unit_cost
            "operator": "==",
            "tolerance": 0.01,
            "message": "Total cost does not match quantity * unit cost",
        },
        "severity": "ERROR",
        "is_active": True,
    })

    # Rule 5: AI-powered validation
    rules.append({
        "name": "AI Property Value Assessment",
        "description": "Use AI to validate property values are reasonable",
        "sector_id": 1,  # Residential sector
        "data_type": "property_data",
        "rule_type": "custom",
        "rule_definition": {
            "check_type": "ai_validation",
            "fields": ["sale_price", "estimated_value", "square_feet", "location"],
        },
        "severity": "INFO",
        "is_active": True,
        "use_ai_validation": True,
        "ai_prompt_template": (
            "Analyze this property data and determine if the sale price is "
            "reasonable given the property characteristics. Property: {data}"
        ),
    })

    return rules


# ===== Example 7: Data Transformation =====

def data_transformation_example():
    """Example of transforming data before ingestion"""

    # Original data with inconsistent field names
    raw_data = {
        "addr": "123 Main St",
        "beds": "3",
        "baths": "2.5",
        "sqft": "2100",
        "price": "350000",
    }

    # Field mapping to standardize names
    field_mapping = {
        "addr": "property_address",
        "beds": "bedrooms",
        "baths": "bathrooms",
        "sqft": "square_feet",
        "price": "sale_price",
    }

    # Transformation rules
    transformation_rules = [
        {
            "field": "property_address",
            "transformation_type": "uppercase",
        },
        {
            "field": "bedrooms",
            "transformation_type": "round",
            "parameters": {"decimals": 0},
        },
        {
            "field": "sale_price",
            "transformation_type": "round",
            "parameters": {"decimals": 2},
        },
    ]

    return {
        "raw_data": raw_data,
        "field_mapping": field_mapping,
        "transformation_rules": transformation_rules,
    }


# ===== Example 8: Querying Sector Data =====

def query_sector_data_example():
    """Example of querying sector data"""

    # Query parameters
    query_params = {
        "sector_id": 1,
        "data_type": "property_data",
        "quality_status": "PASSED",
        "is_valid": True,
        "tags": ["q1_2024", "single_family"],
        "limit": 50,
        "offset": 0,
    }

    # This would be used in a GET request:
    # GET /api/v1/data/sectors/1/data?data_type=property_data&quality_status=PASSED&is_valid=true&tags=q1_2024,single_family&limit=50

    return query_params


# ===== Example 9: Batch Approval Workflow =====

def batch_approval_workflow():
    """Example workflow for reviewing and approving data batches"""

    workflow = {
        "step_1_ingest": {
            "description": "Ingest data and get batch_id",
            "endpoint": "POST /api/v1/data/ingest",
            "response_example": {
                "batch_id": "BATCH-A1B2C3D4E5F6",
                "quality_status": "NEEDS_REVIEW",
                "quality_score": 85,
            },
        },
        "step_2_review": {
            "description": "Get batch details and quality report",
            "endpoint": "GET /api/v1/data/batches/BATCH-A1B2C3D4E5F6",
            "review_checklist": [
                "Check quality score (>= 80 recommended)",
                "Review quality issues in report",
                "Verify data completeness",
                "Check for anomalies flagged by AI",
            ],
        },
        "step_3_approve_or_reject": {
            "description": "Approve or reject the batch",
            "approve_endpoint": "POST /api/v1/data/batches/BATCH-A1B2C3D4E5F6/approve",
            "reject_endpoint": "POST /api/v1/data/batches/BATCH-A1B2C3D4E5F6/reject",
            "reject_payload": {
                "reason": "Data contains too many errors, please review and resubmit",
            },
        },
        "step_4_query_data": {
            "description": "Query the approved data",
            "endpoint": "GET /api/v1/data/sectors/1/data?is_valid=true",
        },
    }

    return workflow


# ===== Example 10: Multi-Sector Analytics =====

def multi_sector_analytics_example():
    """Example of analyzing data across multiple sectors"""

    analytics_queries = {
        "residential_stats": {
            "endpoint": "GET /api/v1/sectors/1/stats",
            "description": "Get residential sector statistics",
        },
        "commercial_stats": {
            "endpoint": "GET /api/v1/sectors/2/stats",
            "description": "Get commercial sector statistics",
        },
        "infrastructure_stats": {
            "endpoint": "GET /api/v1/sectors/3/stats",
            "description": "Get infrastructure sector statistics",
        },
        "cross_sector_comparison": {
            "description": "Compare quality metrics across sectors",
            "metrics": [
                "average_quality_score",
                "total_records",
                "valid_records_percentage",
                "common_data_quality_issues",
            ],
        },
    }

    return analytics_queries


if __name__ == "__main__":
    # Print examples
    print("=" * 80)
    print("DATA INGESTION EXAMPLES")
    print("=" * 80)

    print("\n1. Residential Property Data:")
    print(json.dumps(residential_property_data_example(), indent=2))

    print("\n2. Commercial Lease Data:")
    print(json.dumps(commercial_lease_data_example(), indent=2))

    print("\n3. Infrastructure Material Costs:")
    print(json.dumps(infrastructure_material_cost_example(), indent=2))

    print("\n4. Creating a Sector:")
    print(json.dumps(create_sector_example(), indent=2))

    print("\n5. Data Quality Rules:")
    for idx, rule in enumerate(data_quality_rule_examples(), 1):
        print(f"\n   Rule {idx}: {rule['name']}")
        print(f"   {json.dumps(rule, indent=4)}")

    print("\n6. Data Transformation:")
    print(json.dumps(data_transformation_example(), indent=2))

    print("\n7. Batch Approval Workflow:")
    print(json.dumps(batch_approval_workflow(), indent=2))

    print("\n" + "=" * 80)

# API Guide

## Authentication

All API endpoints (except `/auth/register` and `/auth/login`) require authentication via JWT tokens.

### Register a New User

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "johndoe",
    "password": "secure_password",
    "full_name": "John Doe",
    "phone": "+1-555-0100"
  }'
```

### Login

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=johndoe&password=secure_password"
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Using the Token

Include the token in the Authorization header for all subsequent requests:

```bash
curl -X GET "http://localhost:8000/api/v1/projects" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Projects

### Create a Project

```bash
curl -X POST "http://localhost:8000/api/v1/projects/" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "project_number": "PRJ-2024-001",
    "name": "Downtown Bridge Construction",
    "description": "Construction of new pedestrian bridge",
    "address": "123 Main St",
    "city": "San Francisco",
    "state": "CA",
    "zip_code": "94102",
    "total_budget": 5000000.00,
    "start_date": "2024-01-15T00:00:00Z",
    "estimated_completion_date": "2025-12-31T00:00:00Z"
  }'
```

### List Projects

```bash
curl -X GET "http://localhost:8000/api/v1/projects/?skip=0&limit=10" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Get Project Details

```bash
curl -X GET "http://localhost:8000/api/v1/projects/1" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Update Project

```bash
curl -X PATCH "http://localhost:8000/api/v1/projects/1" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "active",
    "total_budget": 5500000.00
  }'
```

### Add Project Member

```bash
curl -X POST "http://localhost:8000/api/v1/projects/1/members" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 2,
    "role": "project_manager",
    "company_id": 1
  }'
```

## RFIs (Requests for Information)

### Create an RFI

```bash
curl -X POST "http://localhost:8000/api/v1/projects/1/rfis" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "rfi_number": "RFI-001",
    "subject": "Clarification on Foundation Details",
    "question": "Please provide additional details on foundation depth requirements for columns A1-A4.",
    "priority": "high",
    "drawing_reference": "S-101",
    "specification_section": "03 30 00",
    "location": "Grid A, Columns 1-4",
    "due_date": "2024-02-15T00:00:00Z"
  }'
```

### List RFIs

```bash
curl -X GET "http://localhost:8000/api/v1/projects/1/rfis" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Get RFI Details

```bash
curl -X GET "http://localhost:8000/api/v1/projects/1/rfis/1" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Add RFI Response

```bash
curl -X POST "http://localhost:8000/api/v1/projects/1/rfis/1/responses" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "response": "Foundation depth for columns A1-A4 should be 8 feet below grade as shown in detail 5/S-102."
  }'
```

### Update RFI Status

```bash
curl -X PATCH "http://localhost:8000/api/v1/projects/1/rfis/1" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "answered"
  }'
```

## Response Codes

- `200 OK` - Request successful
- `201 Created` - Resource created successfully
- `204 No Content` - Request successful, no content to return
- `400 Bad Request` - Invalid request data
- `401 Unauthorized` - Missing or invalid authentication
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - Resource not found
- `422 Unprocessable Entity` - Validation error

## Pagination

Most list endpoints support pagination via `skip` and `limit` query parameters:

```bash
# Get items 20-29
curl -X GET "http://localhost:8000/api/v1/projects/?skip=20&limit=10" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Interactive Documentation

FastAPI provides interactive API documentation at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

These interfaces allow you to test API endpoints directly from your browser.

# Capital Infrastructure Management Pipeline

A comprehensive construction and capital infrastructure management platform similar to Procore, designed for managing construction projects, financials, documents, and field operations.

## Features

### Core Modules

1. **Project Management**
   - Project creation and configuration
   - Task and schedule management
   - Milestone tracking
   - Team and role assignments

2. **Financial Management**
   - Budget tracking and forecasting
   - Cost codes and cost types
   - Change orders and variations
   - Invoicing and payment applications
   - Commitment tracking

3. **Document Management**
   - Centralized document repository
   - Version control for drawings and specs
   - Document approval workflows
   - Folder structure and permissions

4. **RFIs (Requests for Information)**
   - RFI creation and routing
   - Response tracking
   - Due date management
   - Impact analysis

5. **Submittals**
   - Submittal log and tracking
   - Review and approval workflow
   - Specification compliance
   - Submittal schedules

6. **Daily Reports**
   - Construction logs
   - Weather tracking
   - Labor and equipment hours
   - Work performed
   - Safety observations

7. **Quality & Safety**
   - Inspection checklists
   - Safety incidents
   - Punch lists
   - Quality control documentation

8. **Directory**
   - Company and contact management
   - Subcontractor database
   - Vendor information

## Architecture

- **Backend**: Python 3.11+ with FastAPI
- **Database**: PostgreSQL with SQLAlchemy ORM
- **API**: RESTful API with OpenAPI/Swagger documentation
- **Authentication**: JWT-based authentication
- **Storage**: Local filesystem or S3-compatible storage

## Getting Started

### Prerequisites

- Python 3.11 or higher
- PostgreSQL 14 or higher
- pip (Python package manager)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd construction-agent
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your database credentials and settings
```

5. Initialize the database:
```bash
python scripts/init_db.py
```

6. Run migrations:
```bash
alembic upgrade head
```

7. Start the development server:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`
API documentation at `http://localhost:8000/docs`

## Project Structure

```
construction-agent/
├── app/
│   ├── api/              # API endpoints
│   │   ├── v1/           # API version 1
│   │   │   ├── endpoints/
│   │   │   └── router.py
│   ├── core/             # Core configuration
│   │   ├── config.py
│   │   ├── security.py
│   │   └── database.py
│   ├── models/           # SQLAlchemy models
│   ├── schemas/          # Pydantic schemas
│   ├── services/         # Business logic
│   ├── utils/            # Utility functions
│   └── main.py           # Application entry point
├── alembic/              # Database migrations
├── scripts/              # Utility scripts
├── tests/                # Test suite
├── docs/                 # Documentation
├── .env.example          # Example environment variables
├── requirements.txt      # Python dependencies
└── README.md
```

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Development

### Running Tests

```bash
pytest
```

### Code Formatting

```bash
black app/
isort app/
```

### Linting

```bash
flake8 app/
mypy app/
```

## Deployment

See [DEPLOYMENT.md](docs/DEPLOYMENT.md) for production deployment instructions.

## License

MIT License

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](docs/CONTRIBUTING.md) for details.

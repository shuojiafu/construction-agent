"""Database initialization script."""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from app.core.database import Base, engine
from app.core.security import get_password_hash
from app.models import (
    User,
    Project,
    Company,
    Contact,
)


def init_db():
    """Initialize the database."""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")


def create_default_user():
    """Create a default admin user."""
    from sqlalchemy.orm import Session

    db = Session(bind=engine)

    # Check if admin user already exists
    admin = db.query(User).filter(User.username == "admin").first()
    if admin:
        print("Admin user already exists")
        db.close()
        return

    # Create admin user
    admin = User(
        email="admin@example.com",
        username="admin",
        hashed_password=get_password_hash("admin123"),
        full_name="System Administrator",
        is_active=True,
        is_superuser=True,
    )
    db.add(admin)
    db.commit()
    print("Default admin user created!")
    print("  Username: admin")
    print("  Password: admin123")
    print("  ⚠️  Please change this password in production!")
    db.close()


if __name__ == "__main__":
    init_db()
    create_default_user()
    print("\n✅ Database initialization complete!")

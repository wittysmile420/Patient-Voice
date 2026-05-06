"""
Shared test fixtures and test database configuration.
"""

import sys
import os
import pytest

# Ensure the backend directory is on the path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.database import Base, get_db
from app.core.security import get_password_hash
from app.models.domain import User, Department, Category
from main import app

# In-memory SQLite for tests
TEST_DATABASE_URL = "sqlite:///./test_patient_voice.db"
test_engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_database():
    """Reset database for each test."""
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    # Seed minimum required data
    db = TestSessionLocal()
    pwd = get_password_hash("password123")

    dept = Department(name="Billing", description="Test billing dept")
    db.add(dept)
    db.commit()
    db.refresh(dept)

    cat = Category(name="Billing Error", default_department_id=dept.id, sla_hours=48)
    db.add(cat)
    db.commit()

    admin = User(name="Admin", email="admin@test.com", hashed_password=pwd, role="Admin")
    manager = User(name="Manager", email="manager@test.com", hashed_password=pwd, role="Manager")
    triage = User(name="Triage", email="triage@test.com", hashed_password=pwd, role="Triage")
    staff = User(name="Staff", email="staff@test.com", hashed_password=pwd, role="Staff", department_id=dept.id)
    patient = User(name="Patient", email="patient@test.com", hashed_password=pwd, role="Patient")
    patient2 = User(name="Patient2", email="patient2@test.com", hashed_password=pwd, role="Patient")
    auditor = User(name="Auditor", email="auditor@test.com", hashed_password=pwd, role="Auditor")

    db.add_all([admin, manager, triage, staff, patient, patient2, auditor])
    db.commit()
    db.close()

    yield

    Base.metadata.drop_all(bind=test_engine)
    # Clean up test DB file
    if os.path.exists("test_patient_voice.db"):
        try:
            os.remove("test_patient_voice.db")
        except PermissionError:
            pass


@pytest.fixture
def client():
    return TestClient(app)


def get_token(client: TestClient, email: str, password: str = "password123") -> str:
    """Helper to get a JWT token for a user."""
    resp = client.post("/api/auth/login", data={"username": email, "password": password})
    assert resp.status_code == 200, f"Login failed for {email}: {resp.json()}"
    return resp.json()["access_token"]


def auth_header(token: str) -> dict:
    """Helper to create auth header."""
    return {"Authorization": f"Bearer {token}"}

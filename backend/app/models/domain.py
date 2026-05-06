"""
SQLAlchemy Domain Models.
Defines the complete database schema for the Patient Voice system.
All models use timezone-aware timestamps and include indexes for common queries.
"""

from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    ForeignKey,
    DateTime,
    Text,
    Index,
)
from sqlalchemy.orm import relationship

from app.database import Base


def _utcnow():
    return datetime.now(timezone.utc)


# ---------------------------------------------------------------------------
# User
# ---------------------------------------------------------------------------
class User(Base):
    """
    System user. Role determines RBAC permissions.
    Roles: Admin, Manager, Triage, Staff, Patient, Auditor
    """

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)  # Admin | Manager | Triage | Staff | Patient | Auditor
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    status = Column(String(20), default="active")  # active | inactive | suspended
    created_at = Column(DateTime, default=_utcnow)

    department = relationship("Department", back_populates="users")
    cases_submitted = relationship(
        "Case", foreign_keys="[Case.patient_id]", back_populates="patient"
    )
    cases_assigned = relationship(
        "Case", foreign_keys="[Case.assigned_to_id]", back_populates="assigned_to"
    )
    notifications = relationship("Notification", back_populates="user")


# ---------------------------------------------------------------------------
# Department
# ---------------------------------------------------------------------------
class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True, nullable=False)
    description = Column(String(500))

    users = relationship("User", back_populates="department")
    categories = relationship("Category", back_populates="default_department")
    cases = relationship("Case", back_populates="department")


# ---------------------------------------------------------------------------
# Category
# ---------------------------------------------------------------------------
class Category(Base):
    """
    Issue categories (e.g. Billing Error, Cleanliness).
    Each category defines a default department and SLA hours for resolution.
    """

    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True, nullable=False)
    default_department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    sla_hours = Column(Integer, default=24)

    default_department = relationship("Department", back_populates="categories")
    cases = relationship("Case", back_populates="category")


# ---------------------------------------------------------------------------
# Case (Complaint / Feedback)
# ---------------------------------------------------------------------------
class Case(Base):
    """
    Core entity for a patient complaint or feedback submission.
    Supports both authenticated patients and anonymous submissions via tracking token.
    """

    __tablename__ = "cases"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(300), index=True, nullable=False)
    description = Column(Text, nullable=False)
    patient_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    anonymous_token = Column(String(100), unique=True, index=True, nullable=True)

    # Workflow state
    status = Column(String(30), default="SUBMITTED", index=True)
    # SUBMITTED | ACKNOWLEDGED | IN_REVIEW | ACTION_REQUIRED | RESOLVED | CLOSED | REOPENED | REJECTED
    priority = Column(String(20), default="Medium", index=True)  # Low | Medium | High | Critical
    is_escalated = Column(Boolean, default=False, index=True)

    # Assignment
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=True, index=True)
    assigned_to_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    # SLA tracking
    sla_due_at = Column(DateTime, nullable=True, index=True)

    # Submission metadata
    incident_date = Column(DateTime, nullable=True)
    location = Column(String(200), nullable=True)
    contact_preference = Column(String(50), default="in_app")  # in_app | email | phone
    severity = Column(String(20), default="Medium")  # informational | minor | moderate | major | critical

    # Resolution
    resolution_summary = Column(Text, nullable=True)
    closure_note = Column(Text, nullable=True)

    # Resolution Satisfaction (CSAT)
    satisfaction_rating = Column(Integer, nullable=True) # 1-5 scale
    satisfaction_comment = Column(Text, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=_utcnow, index=True)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)
    resolved_at = Column(DateTime, nullable=True)
    closed_at = Column(DateTime, nullable=True)
    first_response_at = Column(DateTime, nullable=True)

    # Relationships
    patient = relationship("User", foreign_keys=[patient_id], back_populates="cases_submitted")
    assigned_to = relationship("User", foreign_keys=[assigned_to_id], back_populates="cases_assigned")
    department = relationship("Department", back_populates="cases")
    category = relationship("Category", back_populates="cases")
    messages = relationship("CaseMessage", back_populates="case", order_by="CaseMessage.created_at")
    events = relationship("CaseEvent", back_populates="case", order_by="CaseEvent.created_at")
    attachments = relationship("Attachment", back_populates="case")

    # Composite indexes for common queries
    __table_args__ = (
        Index("ix_cases_status_priority", "status", "priority"),
        Index("ix_cases_dept_status", "department_id", "status"),
        Index("ix_cases_sla_status", "sla_due_at", "status"),
    )


# ---------------------------------------------------------------------------
# CaseMessage
# ---------------------------------------------------------------------------
class CaseMessage(Base):
    """
    Messages on a case. Can be patient-visible or internal (staff-only) notes.
    """

    __tablename__ = "case_messages"

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    message = Column(Text, nullable=False)
    is_internal = Column(Boolean, default=False)
    created_at = Column(DateTime, default=_utcnow)

    case = relationship("Case", back_populates="messages")
    user = relationship("User")


# ---------------------------------------------------------------------------
# CaseEvent / Audit Log (immutable)
# ---------------------------------------------------------------------------
class CaseEvent(Base):
    """
    Immutable audit trail for every action on a case.
    Records state transitions, assignments, escalations, etc.
    """

    __tablename__ = "case_events"

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False)
    old_state = Column(String(30), nullable=True)
    new_state = Column(String(30), nullable=True)
    details = Column(Text, nullable=True)
    created_at = Column(DateTime, default=_utcnow, index=True)

    case = relationship("Case", back_populates="events")
    user = relationship("User")


# ---------------------------------------------------------------------------
# Attachment
# ---------------------------------------------------------------------------
class Attachment(Base):
    """File attachments for cases. Access-controlled downloads."""

    __tablename__ = "attachments"

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    content_type = Column(String(100), nullable=False)
    size_bytes = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=_utcnow)

    case = relationship("Case", back_populates="attachments")
    user = relationship("User")


# ---------------------------------------------------------------------------
# Notification
# ---------------------------------------------------------------------------
class Notification(Base):
    """In-app notifications for users."""

    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    link = Column(String(300), nullable=True)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=_utcnow)

    user = relationship("User", back_populates="notifications")

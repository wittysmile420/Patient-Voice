"""
Pydantic Data Transfer Objects (DTOs).
Handles request validation and response serialization.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ──────────────────────────── Auth / Users ────────────────────────────

class PatientRegister(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=6, max_length=128)


class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=6, max_length=128)
    role: str = Field(..., pattern="^(Admin|Manager|Triage|Staff|Patient|Auditor)$")
    department_id: Optional[int] = None


class UserUpdate(BaseModel):
    name: Optional[str] = None
    role: Optional[str] = None
    department_id: Optional[int] = None
    status: Optional[str] = None


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str
    department_id: Optional[int] = None
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


# ──────────────────────────── Department ────────────────────────────

class DepartmentCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)


class DepartmentUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class DepartmentResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None

    class Config:
        from_attributes = True


# ──────────────────────────── Category ────────────────────────────

class CategoryCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    default_department_id: Optional[int] = None
    sla_hours: int = Field(24, ge=1, le=720)


class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    default_department_id: Optional[int] = None
    sla_hours: Optional[int] = None


class CategoryResponse(BaseModel):
    id: int
    name: str
    default_department_id: Optional[int] = None
    sla_hours: int

    class Config:
        from_attributes = True


# ──────────────────────────── Case ────────────────────────────

class CaseSubmit(BaseModel):
    """Patient submits a new complaint/feedback."""
    title: str = Field(..., min_length=3, max_length=300)
    description: str = Field(..., min_length=10, max_length=5000)
    category_id: Optional[int] = None
    department_id: Optional[int] = None
    priority: str = Field("Medium", pattern="^(Low|Medium|High|Critical)$")
    incident_date: Optional[datetime] = None
    location: Optional[str] = Field(None, max_length=200)
    contact_preference: str = Field("in_app", pattern="^(in_app|email|phone)$")
    severity: str = Field("Medium", pattern="^(Low|Medium|High|Critical)$")


class CaseUpdate(BaseModel):
    """Staff/Manager updates case state or assignment."""
    status: Optional[str] = None
    priority: Optional[str] = None
    category_id: Optional[int] = None
    department_id: Optional[int] = None
    assigned_to_id: Optional[int] = None
    is_escalated: Optional[bool] = None
    resolution_summary: Optional[str] = None
    closure_note: Optional[str] = None


class CSATSubmit(BaseModel):
    satisfaction_rating: int = Field(..., ge=1, le=5)
    satisfaction_comment: Optional[str] = Field(None, max_length=1000)


class CaseResponse(BaseModel):
    id: int
    title: str
    description: str
    status: str
    priority: str
    is_escalated: bool
    created_at: datetime
    updated_at: datetime
    sla_due_at: Optional[datetime] = None
    category_id: Optional[int] = None
    department_id: Optional[int] = None
    assigned_to_id: Optional[int] = None
    patient_id: Optional[int] = None
    anonymous_token: Optional[str] = None
    incident_date: Optional[datetime] = None
    location: Optional[str] = None
    contact_preference: Optional[str] = None
    severity: Optional[str] = None
    resolution_summary: Optional[str] = None
    closure_note: Optional[str] = None
    resolved_at: Optional[datetime] = None
    closed_at: Optional[datetime] = None
    first_response_at: Optional[datetime] = None
    satisfaction_rating: Optional[int] = None
    satisfaction_comment: Optional[str] = None

    # Populated in response
    category_name: Optional[str] = None
    department_name: Optional[str] = None
    assigned_to_name: Optional[str] = None
    patient_name: Optional[str] = None
    sla_status: Optional[str] = None  # on_track | at_risk | breached

    class Config:
        from_attributes = True


class CaseListResponse(BaseModel):
    cases: List[CaseResponse]
    total: int
    page: int
    per_page: int


# ──────────────────────────── Messages ────────────────────────────

class MessageCreate(BaseModel):
    message: str = Field(..., min_length=1, max_length=5000)
    is_internal: bool = False


class MessageResponse(BaseModel):
    id: int
    case_id: int
    message: str
    is_internal: bool
    created_at: datetime
    user_id: Optional[int] = None
    user_name: Optional[str] = None

    class Config:
        from_attributes = True


# ──────────────────────────── Events / Audit ────────────────────────────

class EventResponse(BaseModel):
    id: int
    case_id: int
    action: str
    old_state: Optional[str] = None
    new_state: Optional[str] = None
    details: Optional[str] = None
    created_at: datetime
    user_id: Optional[int] = None
    user_name: Optional[str] = None

    class Config:
        from_attributes = True


# ──────────────────────────── Notifications ────────────────────────────

class NotificationResponse(BaseModel):
    id: int
    title: str
    message: str
    link: Optional[str] = None
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ──────────────────────────── Analytics ────────────────────────────

class AnalyticsSummary(BaseModel):
    total_cases: int
    open_cases: int
    closed_cases: int
    resolved_cases: int
    escalated_cases: int
    sla_breached_cases: int
    average_resolution_hours: Optional[float] = None
    average_first_response_hours: Optional[float] = None
    sla_breach_rate: Optional[float] = None
    average_satisfaction_score: Optional[float] = None


class CategoryBreakdown(BaseModel):
    category_name: str
    count: int


class DepartmentBreakdown(BaseModel):
    department_name: str
    count: int


class TimeSeriesPoint(BaseModel):
    date: str
    count: int


class AnalyticsDashboard(BaseModel):
    summary: AnalyticsSummary
    cases_by_category: List[CategoryBreakdown]
    cases_by_department: List[DepartmentBreakdown]
    cases_over_time: List[TimeSeriesPoint]
    status_distribution: dict


# ──────────────────────────── Attachment ────────────────────────────

class AttachmentResponse(BaseModel):
    id: int
    case_id: int
    filename: str
    original_filename: str
    content_type: str
    size_bytes: int
    created_at: datetime

    class Config:
        from_attributes = True

"""
Cases Router: CRUD + workflow transitions for complaints/feedback.
Implements RBAC, SLA computation, audit logging, and pagination.
"""

import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.database import get_db
from app.models.domain import Case, CaseMessage, CaseEvent, Category, User, Notification
from app.schemas.dto import (
    CaseResponse, CaseSubmit, CaseUpdate, CaseListResponse, CSATSubmit,
    MessageCreate, MessageResponse, EventResponse,
)
from app.services.deps import get_current_user, get_optional_user, require_role

router = APIRouter()

# Valid state transitions
VALID_TRANSITIONS = {
    "SUBMITTED": ["ACKNOWLEDGED", "IN_REVIEW", "REJECTED"],
    "ACKNOWLEDGED": ["IN_REVIEW", "REJECTED"],
    "IN_REVIEW": ["ACTION_REQUIRED", "RESOLVED", "REJECTED"],
    "ACTION_REQUIRED": ["IN_REVIEW", "RESOLVED"],
    "RESOLVED": ["CLOSED", "REOPENED"],
    "CLOSED": ["REOPENED"],
    "REOPENED": ["IN_REVIEW", "ACTION_REQUIRED"],
    "REJECTED": ["REOPENED"],
}

# Roles allowed to perform state transitions
TRANSITION_ROLES = {
    "ACKNOWLEDGED": ["Triage", "Staff", "Manager", "Admin"],
    "IN_REVIEW": ["Triage", "Staff", "Manager", "Admin"],
    "ACTION_REQUIRED": ["Triage", "Staff", "Manager", "Admin"],
    "RESOLVED": ["Staff", "Manager", "Admin"],
    "CLOSED": ["Manager", "Admin"],
    "REOPENED": ["Patient", "Manager", "Admin"],
    "REJECTED": ["Triage", "Manager", "Admin"],
}


def _compute_sla(case: Case, category: Category) -> datetime:
    """Compute SLA due date from category SLA hours and case priority."""
    multiplier = {"Critical": 0.5, "High": 0.75, "Medium": 1.0, "Low": 1.5}
    hours = category.sla_hours * multiplier.get(case.priority, 1.0)
    return datetime.now(timezone.utc) + timedelta(hours=hours)


def _get_sla_status(case: Case) -> Optional[str]:
    """Determine SLA status: on_track, at_risk, or breached."""
    if not case.sla_due_at:
        return None
    if case.status in ("RESOLVED", "CLOSED", "REJECTED"):
        return "completed"
    now = datetime.now(timezone.utc)
    sla = case.sla_due_at.replace(tzinfo=timezone.utc) if case.sla_due_at.tzinfo is None else case.sla_due_at
    if now > sla:
        return "breached"
    remaining = (sla - now).total_seconds() / 3600
    if remaining < 4:
        return "at_risk"
    return "on_track"


def _enrich_case(case: Case) -> CaseResponse:
    """Convert a Case ORM object to a CaseResponse with extra computed fields."""
    resp = CaseResponse.model_validate(case)
    resp.category_name = case.category.name if case.category else None
    resp.department_name = case.department.name if case.department else None
    resp.assigned_to_name = case.assigned_to.name if case.assigned_to else None
    resp.patient_name = case.patient.name if case.patient else "Anonymous"
    resp.sla_status = _get_sla_status(case)
    return resp


def _create_notification(db: Session, user_id: int, title: str, message: str, link: str = None):
    """Create an in-app notification."""
    notif = Notification(user_id=user_id, title=title, message=message, link=link)
    db.add(notif)


# ─────────────────────────── CREATE ───────────────────────────

@router.post("/", response_model=CaseResponse, status_code=status.HTTP_201_CREATED)
def create_case(
    case_in: CaseSubmit,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    """
    Submit a new complaint/feedback case.
    Works for both authenticated patients and anonymous users (tracking token generated).
    """
    new_case = Case(
        title=case_in.title,
        description=case_in.description,
        priority=case_in.priority,
        severity=case_in.severity,
        incident_date=case_in.incident_date,
        location=case_in.location,
        contact_preference=case_in.contact_preference,
        status="SUBMITTED",
    )

    # Assign patient or generate anonymous token
    if current_user and current_user.role == "Patient":
        new_case.patient_id = current_user.id
    else:
        new_case.anonymous_token = str(uuid.uuid4())

    # Optional category/department from form
    if case_in.category_id:
        cat = db.query(Category).filter(Category.id == case_in.category_id).first()
        if cat:
            new_case.category_id = cat.id
            if not case_in.department_id and cat.default_department_id:
                new_case.department_id = cat.default_department_id
            new_case.sla_due_at = _compute_sla(new_case, cat)

    if case_in.department_id:
        new_case.department_id = case_in.department_id

    db.add(new_case)
    db.commit()
    db.refresh(new_case)

    # Audit event
    event = CaseEvent(
        case_id=new_case.id,
        user_id=current_user.id if current_user else None,
        action="Case Created",
        new_state="SUBMITTED",
        details=f"Priority: {new_case.priority}",
    )
    db.add(event)

    # Notify triage staff
    triage_users = db.query(User).filter(User.role == "Triage", User.status == "active").all()
    for tu in triage_users:
        _create_notification(
            db, tu.id,
            "New Case Submitted",
            f"Case #{new_case.id}: {new_case.title}",
            f"/case/{new_case.id}",
        )

    db.commit()
    return _enrich_case(new_case)


# ─────────────────────────── LIST ───────────────────────────

@router.get("/", response_model=CaseListResponse)
def list_cases(
    status_filter: Optional[str] = Query(None, alias="status"),
    priority: Optional[str] = None,
    department_id: Optional[int] = None,
    category_id: Optional[int] = None,
    is_escalated: Optional[bool] = None,
    search: Optional[str] = None,
    sla_risk: Optional[str] = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    List cases with filtering, search, and pagination.
    RBAC enforced: Patients see only their own; Staff see their department.
    """
    query = db.query(Case)

    # RBAC row-level filtering
    if current_user.role == "Patient":
        query = query.filter(Case.patient_id == current_user.id)
    elif current_user.role == "Staff":
        query = query.filter(Case.department_id == current_user.department_id)
    # Triage, Manager, Admin, Auditor see all

    # Filters
    if status_filter:
        query = query.filter(Case.status == status_filter)
    if priority:
        query = query.filter(Case.priority == priority)
    if department_id and current_user.role in ("Admin", "Manager", "Triage", "Auditor"):
        query = query.filter(Case.department_id == department_id)
    if category_id:
        query = query.filter(Case.category_id == category_id)
    if is_escalated is not None:
        query = query.filter(Case.is_escalated == is_escalated)
    if search:
        query = query.filter(
            or_(
                Case.title.ilike(f"%{search}%"),
                Case.description.ilike(f"%{search}%"),
            )
        )

    # SLA risk filter
    if sla_risk == "breached":
        now = datetime.now(timezone.utc)
        query = query.filter(
            Case.sla_due_at < now,
            Case.status.notin_(["RESOLVED", "CLOSED", "REJECTED"]),
        )
    elif sla_risk == "at_risk":
        now = datetime.now(timezone.utc)
        four_hours = now + timedelta(hours=4)
        query = query.filter(
            Case.sla_due_at > now,
            Case.sla_due_at < four_hours,
            Case.status.notin_(["RESOLVED", "CLOSED", "REJECTED"]),
        )

    total = query.count()
    cases = (
        query.order_by(Case.created_at.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    return CaseListResponse(
        cases=[_enrich_case(c) for c in cases],
        total=total,
        page=page,
        per_page=per_page,
    )


# ─────────────────────────── TRACK BY TOKEN ───────────────────────────

@router.get("/track/{token}", response_model=CaseResponse)
def track_anonymous_case(token: str, db: Session = Depends(get_db)):
    """Track an anonymous case by its unique tracking token."""
    case = db.query(Case).filter(Case.anonymous_token == token).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    return _enrich_case(case)


# ─────────────────────────── GET BY ID ───────────────────────────

@router.get("/{case_id}", response_model=CaseResponse)
def get_case(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get case details. RBAC enforced."""
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    # RBAC: patients only see own, staff only see their dept
    if current_user.role == "Patient" and case.patient_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this case")
    if current_user.role == "Staff" and case.department_id != current_user.department_id:
        raise HTTPException(status_code=403, detail="Not authorized to view this case")

    return _enrich_case(case)


# ─────────────────────────── UPDATE / STATE TRANSITION ───────────────────────────

@router.patch("/{case_id}", response_model=CaseResponse)
def update_case(
    case_id: int,
    case_in: CaseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Update case metadata and/or perform state transitions.
    Validates transition rules and role permissions.
    """
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    # Patients can only reopen
    if current_user.role == "Patient":
        if case.patient_id != current_user.id:
            raise HTTPException(status_code=403, detail="Not authorized")
        if case_in.status and case_in.status != "REOPENED":
            raise HTTPException(status_code=403, detail="Patients can only reopen cases")
        # Only allow status change
        allowed_fields = {"status"}
        for field in case_in.model_fields_set:
            if field not in allowed_fields and field != "status":
                raise HTTPException(status_code=403, detail="Patients cannot modify case fields")

    old_status = case.status
    audit_details = []

    # State transition validation
    if case_in.status and case_in.status != old_status:
        new_status = case_in.status
        valid_next = VALID_TRANSITIONS.get(old_status, [])
        if new_status not in valid_next:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid transition from {old_status} to {new_status}. Valid: {valid_next}",
            )
        allowed_roles = TRANSITION_ROLES.get(new_status, [])
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail=f"Role '{current_user.role}' cannot transition to '{new_status}'",
            )

        # Closing requires resolution summary
        if new_status == "CLOSED":
            if not case_in.resolution_summary and not case.resolution_summary:
                raise HTTPException(
                    status_code=400,
                    detail="Resolution summary is required to close a case",
                )
            if case_in.resolution_summary:
                case.resolution_summary = case_in.resolution_summary
                # Add resolution as a visible message
                msg = CaseMessage(
                    case_id=case.id,
                    user_id=current_user.id,
                    message=f"Resolution: {case_in.resolution_summary}",
                    is_internal=False,
                )
                db.add(msg)
            if case_in.closure_note:
                case.closure_note = case_in.closure_note
                # Closure note is internal
                msg = CaseMessage(
                    case_id=case.id,
                    user_id=current_user.id,
                    message=f"Internal Closure Note: {case_in.closure_note}",
                    is_internal=True,
                )
                db.add(msg)
            case.closed_at = datetime.now(timezone.utc)

        if new_status == "RESOLVED":
            case.resolved_at = datetime.now(timezone.utc)
            if case_in.resolution_summary:
                case.resolution_summary = case_in.resolution_summary

        case.status = new_status
        audit_details.append(f"Status: {old_status} → {new_status}")

        # Notify patient
        if case.patient_id and new_status in ("RESOLVED", "CLOSED", "ACTION_REQUIRED"):
            _create_notification(
                db, case.patient_id,
                f"Case #{case.id} Updated",
                f"Your case status changed to {new_status}",
                f"/case/{case.id}",
            )

    # Category change → SLA recalculation
    if case_in.category_id and case_in.category_id != case.category_id:
        cat = db.query(Category).filter(Category.id == case_in.category_id).first()
        if cat:
            case.category_id = cat.id
            case.sla_due_at = _compute_sla(case, cat)
            if not case.department_id and cat.default_department_id:
                case.department_id = cat.default_department_id
            audit_details.append(f"Category → {cat.name}")

    # Other field updates
    if case_in.priority and case_in.priority != case.priority:
        old_p = case.priority
        case.priority = case_in.priority
        audit_details.append(f"Priority: {old_p} → {case_in.priority}")
        # Recalc SLA if category exists
        if case.category:
            case.sla_due_at = _compute_sla(case, case.category)

    if case_in.department_id and case_in.department_id != case.department_id:
        case.department_id = case_in.department_id
        audit_details.append(f"Department reassigned to ID {case_in.department_id}")

    if case_in.assigned_to_id and case_in.assigned_to_id != case.assigned_to_id:
        assignee = db.query(User).filter(User.id == case_in.assigned_to_id).first()
        if assignee:
            case.assigned_to_id = assignee.id
            audit_details.append(f"Assigned to {assignee.name}")
            # Track first response
            if not case.first_response_at and current_user.role != "Patient":
                case.first_response_at = datetime.now(timezone.utc)
            # Notify assignee
            _create_notification(
                db, assignee.id,
                f"Case #{case.id} Assigned to You",
                f"You have been assigned: {case.title}",
                f"/case/{case.id}",
            )

    if case_in.is_escalated is not None and case_in.is_escalated != case.is_escalated:
        case.is_escalated = case_in.is_escalated
        if case_in.is_escalated:
            audit_details.append("Case ESCALATED")
            # Notify managers
            managers = db.query(User).filter(
                User.role.in_(["Manager", "Admin"]), User.status == "active"
            ).all()
            for m in managers:
                _create_notification(
                    db, m.id,
                    f"Case #{case.id} Escalated",
                    f"Escalated: {case.title}",
                    f"/case/{case.id}",
                )

    db.commit()
    db.refresh(case)

    # Audit event
    if audit_details:
        event = CaseEvent(
            case_id=case.id,
            user_id=current_user.id,
            action="Case Updated",
            old_state=old_status,
            new_state=case.status,
            details="; ".join(audit_details),
        )
        db.add(event)
        db.commit()

    return _enrich_case(case)


# ─────────────────────────── MESSAGES ───────────────────────────

@router.post("/{case_id}/messages", response_model=MessageResponse)
def add_message(
    case_id: int,
    msg_in: MessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Add a message to a case. Patients cannot create internal notes."""
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    # RBAC
    if current_user.role == "Patient" and case.patient_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if current_user.role == "Staff" and case.department_id != current_user.department_id:
        raise HTTPException(status_code=403, detail="Not authorized")

    # Patients cannot post internal notes
    is_internal = msg_in.is_internal
    if current_user.role == "Patient":
        is_internal = False

    new_msg = CaseMessage(
        case_id=case_id,
        user_id=current_user.id,
        message=msg_in.message,
        is_internal=is_internal,
    )
    db.add(new_msg)

    # Track first response from staff
    if not case.first_response_at and current_user.role != "Patient":
        case.first_response_at = datetime.now(timezone.utc)

    # Notify the other party
    if current_user.role == "Patient" and case.assigned_to_id:
        _create_notification(
            db, case.assigned_to_id,
            f"New Message on Case #{case.id}",
            f"Patient replied: {msg_in.message[:80]}...",
            f"/case/{case.id}",
        )
    elif current_user.role != "Patient" and case.patient_id and not is_internal:
        _create_notification(
            db, case.patient_id,
            f"New Message on Case #{case.id}",
            f"Staff responded to your case",
            f"/case/{case.id}",
        )

    # Audit
    event = CaseEvent(
        case_id=case.id,
        user_id=current_user.id,
        action="Message Added" if not is_internal else "Internal Note Added",
        details=msg_in.message[:200],
    )
    db.add(event)

    db.commit()
    db.refresh(new_msg)

    resp = MessageResponse.model_validate(new_msg)
    resp.user_name = current_user.name
    return resp


@router.get("/{case_id}/messages", response_model=list[MessageResponse])
def get_messages(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get messages for a case. Patients only see non-internal messages."""
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    if current_user.role == "Patient" and case.patient_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if current_user.role == "Staff" and case.department_id != current_user.department_id:
        raise HTTPException(status_code=403, detail="Not authorized")

    query = db.query(CaseMessage).filter(CaseMessage.case_id == case_id)
    if current_user.role == "Patient":
        query = query.filter(CaseMessage.is_internal == False)

    messages = query.order_by(CaseMessage.created_at.asc()).all()

    results = []
    for m in messages:
        resp = MessageResponse.model_validate(m)
        resp.user_name = m.user.name if m.user else "Anonymous"
        results.append(resp)
    return results


# ─────────────────────────── EVENTS / AUDIT LOG ───────────────────────────

@router.get("/{case_id}/events", response_model=list[EventResponse])
def get_events(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["Admin", "Manager", "Triage", "Staff", "Auditor"])),
):
    """Get audit trail for a case. Not visible to patients."""
    events = (
        db.query(CaseEvent)
        .filter(CaseEvent.case_id == case_id)
        .order_by(CaseEvent.created_at.asc())
        .all()
    )
    results = []
    for e in events:
        resp = EventResponse.model_validate(e)
        resp.user_name = e.user.name if e.user else "System"
        results.append(resp)
    return results


# ─────────────────────────── CSAT RATING ───────────────────────────

@router.post("/{case_id}/satisfaction", response_model=CaseResponse)
def submit_satisfaction(
    case_id: int,
    csat_in: CSATSubmit,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Submit a Customer Satisfaction score for a CLOSED case."""
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    if current_user.role != "Patient" or case.patient_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only the patient who owns the case can submit a rating")

    if case.status != "CLOSED":
        raise HTTPException(status_code=400, detail="Satisfaction rating can only be submitted for CLOSED cases")

    if case.satisfaction_rating is not None:
        raise HTTPException(status_code=400, detail="Satisfaction rating has already been submitted for this case")

    case.satisfaction_rating = csat_in.satisfaction_rating
    case.satisfaction_comment = csat_in.satisfaction_comment

    # Audit
    event = CaseEvent(
        case_id=case.id,
        user_id=current_user.id,
        action="Satisfaction Rating Submitted",
        details=f"Rating: {csat_in.satisfaction_rating}/5. Comment: {csat_in.satisfaction_comment}",
    )
    db.add(event)
    db.commit()
    db.refresh(case)

    return _enrich_case(case)


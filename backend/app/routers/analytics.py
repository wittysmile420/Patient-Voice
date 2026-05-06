"""
Analytics Router: dashboard metrics, charts, and breakdowns.
Restricted to Manager, Admin, Triage roles.
"""

from datetime import datetime, timezone, timedelta
from collections import defaultdict

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models.domain import Case, Category, Department, CaseEvent
from app.schemas.dto import (
    AnalyticsSummary, AnalyticsDashboard,
    CategoryBreakdown, DepartmentBreakdown, TimeSeriesPoint,
)
from app.services.deps import require_role

router = APIRouter()


@router.get("/dashboard", response_model=AnalyticsDashboard)
def get_dashboard(
    db: Session = Depends(get_db),
    current_user=Depends(require_role(["Admin", "Manager", "Triage"])),
):
    """
    Full analytics dashboard with summary metrics, breakdowns, and time series.
    """
    now = datetime.now(timezone.utc)

    # ── Summary metrics ──
    total = db.query(Case).count()
    open_statuses = ["SUBMITTED", "ACKNOWLEDGED", "IN_REVIEW", "ACTION_REQUIRED", "REOPENED"]
    open_cases = db.query(Case).filter(Case.status.in_(open_statuses)).count()
    resolved_cases = db.query(Case).filter(Case.status == "RESOLVED").count()
    closed_cases = db.query(Case).filter(Case.status == "CLOSED").count()
    escalated_cases = db.query(Case).filter(Case.is_escalated == True).count()
    sla_breached = db.query(Case).filter(
        Case.sla_due_at < now,
        Case.status.in_(open_statuses),
    ).count()

    # Average resolution time (cases that have resolved_at)
    resolved_with_time = (
        db.query(Case)
        .filter(Case.resolved_at.isnot(None))
        .all()
    )
    avg_resolution = None
    if resolved_with_time:
        total_hours = sum(
            (c.resolved_at - c.created_at).total_seconds() / 3600
            for c in resolved_with_time
        )
        avg_resolution = round(total_hours / len(resolved_with_time), 1)

    # Average first response time
    responded = (
        db.query(Case)
        .filter(Case.first_response_at.isnot(None))
        .all()
    )
    avg_first_response = None
    if responded:
        total_hours = sum(
            (c.first_response_at - c.created_at).total_seconds() / 3600
            for c in responded
        )
        avg_first_response = round(total_hours / len(responded), 1)

    # SLA breach rate
    cases_with_sla = db.query(Case).filter(Case.sla_due_at.isnot(None)).count()
    total_breached = db.query(Case).filter(
        Case.sla_due_at < now,
        Case.status.in_(open_statuses + ["RESOLVED", "CLOSED"]),
    ).count()
    breach_rate = round(total_breached / cases_with_sla * 100, 1) if cases_with_sla > 0 else 0.0

    summary = AnalyticsSummary(
        total_cases=total,
        open_cases=open_cases,
        closed_cases=closed_cases,
        resolved_cases=resolved_cases,
        escalated_cases=escalated_cases,
        sla_breached_cases=sla_breached,
        average_resolution_hours=avg_resolution,
        average_first_response_hours=avg_first_response,
        sla_breach_rate=breach_rate,
    )

    # ── Category breakdown ──
    cat_counts = (
        db.query(Category.name, func.count(Case.id))
        .join(Case, Case.category_id == Category.id)
        .group_by(Category.name)
        .all()
    )
    cases_by_category = [
        CategoryBreakdown(category_name=name, count=count)
        for name, count in cat_counts
    ]

    # ── Department breakdown ──
    dept_counts = (
        db.query(Department.name, func.count(Case.id))
        .join(Case, Case.department_id == Department.id)
        .group_by(Department.name)
        .all()
    )
    cases_by_department = [
        DepartmentBreakdown(department_name=name, count=count)
        for name, count in dept_counts
    ]

    # ── Time series (last 30 days) ──
    thirty_days_ago = now - timedelta(days=30)
    recent_cases = (
        db.query(Case)
        .filter(Case.created_at >= thirty_days_ago)
        .all()
    )
    daily_counts = defaultdict(int)
    for c in recent_cases:
        day = c.created_at.strftime("%Y-%m-%d")
        daily_counts[day] += 1

    # Fill in missing days
    cases_over_time = []
    for i in range(30):
        day = (thirty_days_ago + timedelta(days=i)).strftime("%Y-%m-%d")
        cases_over_time.append(TimeSeriesPoint(date=day, count=daily_counts.get(day, 0)))

    # ── Status distribution ──
    all_statuses = [
        "SUBMITTED", "ACKNOWLEDGED", "IN_REVIEW", "ACTION_REQUIRED",
        "RESOLVED", "CLOSED", "REOPENED", "REJECTED",
    ]
    status_dist = {}
    for s in all_statuses:
        status_dist[s] = db.query(Case).filter(Case.status == s).count()

    return AnalyticsDashboard(
        summary=summary,
        cases_by_category=cases_by_category,
        cases_by_department=cases_by_department,
        cases_over_time=cases_over_time,
        status_distribution=status_dist,
    )


@router.get("/metrics", response_model=AnalyticsSummary)
def get_metrics(
    db: Session = Depends(get_db),
    current_user=Depends(require_role(["Admin", "Manager", "Triage"])),
):
    """Lightweight summary metrics endpoint."""
    now = datetime.now(timezone.utc)
    total = db.query(Case).count()
    open_statuses = ["SUBMITTED", "ACKNOWLEDGED", "IN_REVIEW", "ACTION_REQUIRED", "REOPENED"]
    open_cases = db.query(Case).filter(Case.status.in_(open_statuses)).count()
    resolved_cases = db.query(Case).filter(Case.status == "RESOLVED").count()
    closed_cases = db.query(Case).filter(Case.status == "CLOSED").count()
    escalated_cases = db.query(Case).filter(Case.is_escalated == True).count()
    sla_breached = db.query(Case).filter(
        Case.sla_due_at < now,
        Case.status.in_(open_statuses),
    ).count()

    return AnalyticsSummary(
        total_cases=total,
        open_cases=open_cases,
        closed_cases=closed_cases,
        resolved_cases=resolved_cases,
        escalated_cases=escalated_cases,
        sla_breached_cases=sla_breached,
        average_resolution_hours=None,
        average_first_response_hours=None,
        sla_breach_rate=None,
    )


@router.get("/audit-log")
def get_global_audit_log(
    page: int = 1,
    per_page: int = 50,
    db: Session = Depends(get_db),
    current_user=Depends(require_role(["Admin", "Auditor"])),
):
    """Global audit log across all cases. Admin/Auditor only."""
    total = db.query(CaseEvent).count()
    events = (
        db.query(CaseEvent)
        .order_by(CaseEvent.created_at.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )
    return {
        "total": total,
        "page": page,
        "per_page": per_page,
        "events": [
            {
                "id": e.id,
                "case_id": e.case_id,
                "user_id": e.user_id,
                "user_name": e.user.name if e.user else "System",
                "action": e.action,
                "old_state": e.old_state,
                "new_state": e.new_state,
                "details": e.details,
                "created_at": e.created_at.isoformat() if e.created_at else None,
            }
            for e in events
        ],
    }

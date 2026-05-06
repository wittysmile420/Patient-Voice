"""
Database Seed Script.
Creates demo departments, categories, users, cases, messages, and audit events.
Provides sample data across all workflow states for testing and demonstration.
"""

import sys
import os
from datetime import datetime, timedelta, timezone

# Ensure the backend directory is on the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import engine, SessionLocal
from app.models.domain import (
    Base, User, Department, Category, Case, CaseMessage, CaseEvent, Notification,
)
from app.core.security import get_password_hash


def seed_database():
    """Drop and recreate all tables, then populate with demo data."""
    print("🔄 Resetting database...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    now = datetime.now(timezone.utc)

    # ─────────────────────── 1. DEPARTMENTS ───────────────────────
    print("📁 Creating departments...")
    departments = {
        "Billing": Department(name="Billing", description="Handles all financial and insurance complaints"),
        "Facilities": Department(name="Facilities", description="Physical plant, cleanliness, and safety concerns"),
        "Clinical Care": Department(name="Clinical Care", description="Medical care quality and clinical complaints"),
        "Patient Services": Department(name="Patient Services", description="General patient experience and administrative issues"),
        "Emergency": Department(name="Emergency", description="Emergency department specific complaints"),
    }
    for dept in departments.values():
        db.add(dept)
    db.commit()

    # ─────────────────────── 2. CATEGORIES ───────────────────────
    print("📂 Creating categories with SLA rules...")
    categories = {
        "Billing Error": Category(name="Billing Error", default_department_id=departments["Billing"].id, sla_hours=48),
        "Insurance Issue": Category(name="Insurance Issue", default_department_id=departments["Billing"].id, sla_hours=72),
        "Cleanliness": Category(name="Cleanliness", default_department_id=departments["Facilities"].id, sla_hours=24),
        "Safety Hazard": Category(name="Safety Hazard", default_department_id=departments["Facilities"].id, sla_hours=8),
        "Bedside Manner": Category(name="Bedside Manner", default_department_id=departments["Clinical Care"].id, sla_hours=72),
        "Medication Error": Category(name="Medication Error", default_department_id=departments["Clinical Care"].id, sla_hours=12),
        "Wait Time": Category(name="Wait Time", default_department_id=departments["Patient Services"].id, sla_hours=48),
        "Staff Communication": Category(name="Staff Communication", default_department_id=departments["Patient Services"].id, sla_hours=48),
        "Food Quality": Category(name="Food Quality", default_department_id=departments["Patient Services"].id, sla_hours=36),
        "Emergency Response": Category(name="Emergency Response", default_department_id=departments["Emergency"].id, sla_hours=4),
    }
    for cat in categories.values():
        db.add(cat)
    db.commit()

    # ─────────────────────── 3. USERS ───────────────────────
    print("👤 Creating demo users...")
    pwd = get_password_hash("password123")

    users = {
        "admin": User(name="System Admin", email="admin@hospital.com", hashed_password=pwd, role="Admin"),
        "manager": User(name="Quality Manager", email="manager@hospital.com", hashed_password=pwd, role="Manager"),
        "triage": User(name="Triage Officer", email="triage@hospital.com", hashed_password=pwd, role="Triage"),
        "staff_billing": User(name="Billing Representative", email="staff.billing@hospital.com", hashed_password=pwd, role="Staff", department_id=departments["Billing"].id),
        "staff_facilities": User(name="Facilities Coordinator", email="staff.facilities@hospital.com", hashed_password=pwd, role="Staff", department_id=departments["Facilities"].id),
        "staff_clinical": User(name="Clinical Liaison", email="staff.clinical@hospital.com", hashed_password=pwd, role="Staff", department_id=departments["Clinical Care"].id),
        "auditor": User(name="Compliance Auditor", email="auditor@hospital.com", hashed_password=pwd, role="Auditor"),
        "patient1": User(name="John Doe", email="john.doe@example.com", hashed_password=pwd, role="Patient"),
        "patient2": User(name="Jane Smith", email="jane.smith@example.com", hashed_password=pwd, role="Patient"),
        "patient3": User(name="Robert Johnson", email="robert.j@example.com", hashed_password=pwd, role="Patient"),
    }
    for u in users.values():
        db.add(u)
    db.commit()

    # ─────────────────────── 4. CASES ───────────────────────
    print("📋 Creating sample cases across all statuses...")

    case_data = [
        # Case 1: SUBMITTED - fresh
        {
            "title": "Double charged for X-ray on latest visit",
            "description": "I visited the radiology department on April 15 for a chest X-ray. My insurance was charged twice for the same procedure. The amounts are $450 each. I have my EOB showing the duplicate charges. Please rectify this immediately.",
            "patient": users["patient1"],
            "status": "SUBMITTED",
            "priority": "High",
            "category": categories["Billing Error"],
            "department": departments["Billing"],
            "created_delta": timedelta(hours=-2),
        },
        # Case 2: ACKNOWLEDGED - triaged
        {
            "title": "Restroom in waiting area had no soap and wet floor",
            "description": "The restroom near the main waiting area on the 2nd floor had no hand soap, paper towels were on the floor, and there was standing water near the sinks creating a slip hazard. This was observed at approximately 2:30 PM.",
            "patient": users["patient2"],
            "status": "ACKNOWLEDGED",
            "priority": "Medium",
            "category": categories["Cleanliness"],
            "department": departments["Facilities"],
            "created_delta": timedelta(days=-1),
        },
        # Case 3: IN_REVIEW - being investigated
        {
            "title": "Nurse was dismissive about pain concerns",
            "description": "During my stay in Room 302 on April 10-12, the night shift nurse (name withheld) repeatedly dismissed my pain complaints and delayed administering prescribed medication by over 2 hours on two occasions.",
            "patient": users["patient1"],
            "status": "IN_REVIEW",
            "priority": "High",
            "category": categories["Bedside Manner"],
            "department": departments["Clinical Care"],
            "assigned_to": users["staff_clinical"],
            "created_delta": timedelta(days=-3),
        },
        # Case 4: ACTION_REQUIRED - waiting on patient
        {
            "title": "Insurance claim denied for approved procedure",
            "description": "My pre-approved knee MRI (auth #12345) was denied by my insurance after the hospital submitted incorrect procedure codes. I need the hospital to resubmit with the correct codes.",
            "patient": users["patient3"],
            "status": "ACTION_REQUIRED",
            "priority": "High",
            "category": categories["Insurance Issue"],
            "department": departments["Billing"],
            "assigned_to": users["staff_billing"],
            "created_delta": timedelta(days=-5),
        },
        # Case 5: RESOLVED - pending closure
        {
            "title": "Broken wheelchair at entrance",
            "description": "The wheelchair available at the main entrance had a broken right wheel lock. This is a safety concern as patients could roll uncontrolled.",
            "patient": users["patient2"],
            "status": "RESOLVED",
            "priority": "Medium",
            "category": categories["Safety Hazard"],
            "department": departments["Facilities"],
            "assigned_to": users["staff_facilities"],
            "created_delta": timedelta(days=-7),
            "resolved_delta": timedelta(days=-1),
            "resolution": "Wheelchair has been replaced with a new unit. All wheelchairs in the fleet have been inspected.",
        },
        # Case 6: CLOSED - completed
        {
            "title": "4-hour wait in emergency for non-critical issue",
            "description": "I waited over 4 hours in the ER for a sprained ankle. I understand triage priority but there was no communication about expected wait times.",
            "patient": users["patient3"],
            "status": "CLOSED",
            "priority": "Low",
            "category": categories["Wait Time"],
            "department": departments["Patient Services"],
            "created_delta": timedelta(days=-14),
            "resolved_delta": timedelta(days=-10),
            "closed_delta": timedelta(days=-8),
            "resolution": "We apologize for the extended wait. New digital wait-time display boards are being installed in the ER waiting area.",
            "satisfaction_rating": 4,
            "satisfaction_comment": "Wait was long, but I appreciate the follow-up and the new signs.",
        },
        # Case 7: ESCALATED + SLA BREACHED
        {
            "title": "Wrong medication administered during hospital stay",
            "description": "During my stay on April 8, I was given Amoxicillin instead of my prescribed Azithromycin. My chart clearly shows a penicillin allergy. I experienced mild allergic reaction before the error was caught.",
            "patient": users["patient1"],
            "status": "IN_REVIEW",
            "priority": "Critical",
            "category": categories["Medication Error"],
            "department": departments["Clinical Care"],
            "assigned_to": users["staff_clinical"],
            "created_delta": timedelta(days=-4),
            "is_escalated": True,
            "sla_breached": True,
        },
        # Case 8: Anonymous case
        {
            "title": "Staff member was rude at registration desk",
            "description": "The registration staff member at Desk 3 was extremely rude and impatient when I asked questions about the paperwork. They rolled their eyes and sighed loudly.",
            "anonymous": True,
            "status": "SUBMITTED",
            "priority": "Medium",
            "category": categories["Staff Communication"],
            "department": departments["Patient Services"],
            "created_delta": timedelta(hours=-6),
        },
        # Case 9: REOPENED
        {
            "title": "Cold food served during hospital stay",
            "description": "Meals served during my 3-day stay were consistently cold by the time they reached my room (Room 410, 4th floor). The soup was lukewarm at best.",
            "patient": users["patient2"],
            "status": "REOPENED",
            "priority": "Low",
            "category": categories["Food Quality"],
            "department": departments["Patient Services"],
            "created_delta": timedelta(days=-10),
            "resolution": "Issue was escalated to food services department.",
        },
        # Case 10: IN_REVIEW with messages
        {
            "title": "Emergency call button not working in Room 205",
            "description": "The call button in Room 205 was non-functional during my entire 2-day stay. I had to physically get up or shout for help, which is dangerous for a post-surgery patient.",
            "patient": users["patient3"],
            "status": "IN_REVIEW",
            "priority": "Critical",
            "category": categories["Safety Hazard"],
            "department": departments["Facilities"],
            "assigned_to": users["staff_facilities"],
            "created_delta": timedelta(days=-2),
        },
    ]

    created_cases = []
    for cd in case_data:
        created_at = now + cd["created_delta"]
        c = Case(
            title=cd["title"],
            description=cd["description"],
            status=cd["status"],
            priority=cd["priority"],
            category_id=cd["category"].id if cd.get("category") else None,
            department_id=cd["department"].id if cd.get("department") else None,
            created_at=created_at,
            updated_at=created_at,
        )

        if cd.get("anonymous"):
            import uuid
            c.anonymous_token = str(uuid.uuid4())
        elif cd.get("patient"):
            c.patient_id = cd["patient"].id

        if cd.get("assigned_to"):
            c.assigned_to_id = cd["assigned_to"].id
            c.first_response_at = created_at + timedelta(hours=2)

        # SLA
        if cd.get("category"):
            multiplier = {"Critical": 0.5, "High": 0.75, "Medium": 1.0, "Low": 1.5}
            sla_hours = cd["category"].sla_hours * multiplier.get(cd["priority"], 1.0)
            c.sla_due_at = created_at + timedelta(hours=sla_hours)

        if cd.get("sla_breached"):
            c.sla_due_at = created_at + timedelta(hours=2)  # Already past

        if cd.get("is_escalated"):
            c.is_escalated = True

        if cd.get("resolution"):
            c.resolution_summary = cd["resolution"]

        if cd.get("resolved_delta"):
            c.resolved_at = now + cd["resolved_delta"]

        if cd.get("closed_delta"):
            c.closed_at = now + cd["closed_delta"]

        if cd.get("satisfaction_rating"):
            c.satisfaction_rating = cd["satisfaction_rating"]
            c.satisfaction_comment = cd.get("satisfaction_comment")

        db.add(c)
        db.commit()
        db.refresh(c)
        created_cases.append(c)

        # Create audit event for creation
        event = CaseEvent(
            case_id=c.id,
            user_id=cd["patient"].id if cd.get("patient") else None,
            action="Case Created",
            new_state="SUBMITTED",
            details=f"Priority: {c.priority}, Category: {cd['category'].name if cd.get('category') else 'None'}",
            created_at=created_at,
        )
        db.add(event)

        # Additional events for non-SUBMITTED states
        if cd["status"] != "SUBMITTED":
            event2 = CaseEvent(
                case_id=c.id,
                user_id=users["triage"].id,
                action="Case Triaged",
                old_state="SUBMITTED",
                new_state=cd["status"],
                details="Triaged and assigned to department",
                created_at=created_at + timedelta(hours=1),
            )
            db.add(event2)

        if cd.get("is_escalated"):
            event3 = CaseEvent(
                case_id=c.id,
                user_id=users["manager"].id,
                action="Case Escalated",
                old_state=cd["status"],
                new_state=cd["status"],
                details="SLA breach — auto-escalated",
                created_at=created_at + timedelta(hours=3),
            )
            db.add(event3)

    db.commit()

    # ─────────────────────── 5. MESSAGES ───────────────────────
    print("💬 Creating sample messages...")

    # Messages for Case 3 (IN_REVIEW - nurse complaint)
    case3 = created_cases[2]
    messages = [
        CaseMessage(
            case_id=case3.id, user_id=users["triage"].id,
            message="Thank you for reporting this. We are investigating the matter with our nursing supervisor.",
            is_internal=False,
            created_at=case3.created_at + timedelta(hours=2),
        ),
        CaseMessage(
            case_id=case3.id, user_id=users["staff_clinical"].id,
            message="Internal: Checked nursing schedule. Night shift nurse identified. Setting up meeting with supervisor.",
            is_internal=True,
            created_at=case3.created_at + timedelta(hours=8),
        ),
        CaseMessage(
            case_id=case3.id, user_id=users["patient1"].id,
            message="Thank you for looking into this. I want to add that this happened on both April 10 and April 11 nights.",
            is_internal=False,
            created_at=case3.created_at + timedelta(hours=12),
        ),
        CaseMessage(
            case_id=case3.id, user_id=users["staff_clinical"].id,
            message="We appreciate the additional information. Our clinical director has been informed and will be conducting a review.",
            is_internal=False,
            created_at=case3.created_at + timedelta(days=1),
        ),
    ]
    for m in messages:
        db.add(m)

    # Messages for Case 10 (call button)
    case10 = created_cases[9]
    msgs10 = [
        CaseMessage(
            case_id=case10.id, user_id=users["staff_facilities"].id,
            message="We are sending maintenance to inspect Room 205 immediately. We apologize for this safety concern.",
            is_internal=False,
            created_at=case10.created_at + timedelta(hours=1),
        ),
        CaseMessage(
            case_id=case10.id, user_id=users["staff_facilities"].id,
            message="Internal: Maintenance report — wiring issue found. Full call button system in wing B needs inspection.",
            is_internal=True,
            created_at=case10.created_at + timedelta(hours=4),
        ),
    ]
    for m in msgs10:
        db.add(m)

    # ─────────────────────── 6. NOTIFICATIONS ───────────────────────
    print("🔔 Creating sample notifications...")
    notifs = [
        Notification(
            user_id=users["triage"].id,
            title="New Case Submitted",
            message="Case #1: Double charged for X-ray on latest visit",
            link="/case/1",
        ),
        Notification(
            user_id=users["manager"].id,
            title="Case #7 Escalated",
            message="Critical medication error case has been escalated due to SLA breach",
            link="/case/7",
        ),
        Notification(
            user_id=users["patient1"].id,
            title="Case #3 Update",
            message="Your case about nurse concerns is being reviewed by our clinical team",
            link="/case/3",
            is_read=True,
        ),
    ]
    for n in notifs:
        db.add(n)

    db.commit()
    db.close()

    print("\n✅ Database seeded successfully!")
    print("=" * 60)
    print("Demo Accounts (all passwords: password123)")
    print("=" * 60)
    print(f"  Admin:     admin@hospital.com")
    print(f"  Manager:   manager@hospital.com")
    print(f"  Triage:    triage@hospital.com")
    print(f"  Staff:     staff.billing@hospital.com")
    print(f"             staff.facilities@hospital.com")
    print(f"             staff.clinical@hospital.com")
    print(f"  Auditor:   auditor@hospital.com")
    print(f"  Patient:   john.doe@example.com")
    print(f"             jane.smith@example.com")
    print(f"             robert.j@example.com")
    print("=" * 60)
    print(f"  Total cases created: {len(created_cases)}")
    print(f"  Statuses: SUBMITTED, ACKNOWLEDGED, IN_REVIEW,")
    print(f"            ACTION_REQUIRED, RESOLVED, CLOSED,")
    print(f"            REOPENED, ESCALATED+BREACHED")
    print("=" * 60)


if __name__ == "__main__":
    seed_database()

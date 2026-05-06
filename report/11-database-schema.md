# Database Schema — Patient Voice System

## Overview

The system uses **SQLite** in development (file: `backend/patient_voice.db`) with **SQLAlchemy 2.0** as the ORM. The schema is designed for easy migration to PostgreSQL by simply changing the connection string in `backend/app/database.py`.

**All timestamps** are stored in **UTC** using `datetime.now(timezone.utc)`.  
**All passwords** are stored as `bcrypt`-hashed strings — never plain text.

---

## Table: `users`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INTEGER | PK, auto-increment | System-assigned unique identifier |
| `name` | VARCHAR(120) | NOT NULL, indexed | User's full display name |
| `email` | VARCHAR(255) | UNIQUE, NOT NULL, indexed | Login credential and communication address |
| `hashed_password` | VARCHAR(255) | NOT NULL | bcrypt hash (`$2b$12$...`) |
| `role` | VARCHAR(20) | NOT NULL | `Admin` \| `Manager` \| `Triage` \| `Staff` \| `Patient` \| `Auditor` |
| `department_id` | INTEGER | FK → departments.id, nullable | Only applicable for Staff role |
| `status` | VARCHAR(20) | default `active` | `active` \| `inactive` \| `suspended` |
| `created_at` | DATETIME | default UTC now | Account creation timestamp |

**Role Capability Matrix:**

| Role | Submit Cases | View All Cases | Triage/Assign | Close Cases | View Analytics | Manage Users |
|---|---|---|---|---|---|---|
| Patient | ✅ | Own only | ❌ | ❌ | ❌ | ❌ |
| Staff | ❌ | Dept only | ✅ (limited) | ❌ | ❌ | ❌ |
| Triage | ❌ | ✅ | ✅ | ❌ | ✅ (read) | ❌ |
| Manager | ❌ | ✅ | ✅ | ✅ | ✅ | ❌ |
| Admin | ❌ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Auditor | ❌ | ✅ (read) | ❌ | ❌ | ✅ (read) | ❌ |

---

## Table: `departments`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INTEGER | PK, auto-increment | Unique department identifier |
| `name` | VARCHAR(100) | UNIQUE, NOT NULL, indexed | E.g. "Billing", "Clinical Care" |
| `description` | VARCHAR(500) | nullable | Human-readable description |

**Seeded Departments:**
- Billing — financial and insurance complaints
- Facilities — physical plant, cleanliness, safety
- Clinical Care — medical care quality
- Patient Services — general experience and admin
- Emergency — ER-specific complaints

---

## Table: `categories`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INTEGER | PK, auto-increment | Unique category identifier |
| `name` | VARCHAR(100) | UNIQUE, NOT NULL, indexed | E.g. "Billing Error", "Medication Error" |
| `default_department_id` | INTEGER | FK → departments.id, nullable | Auto-routes new cases to this department |
| `sla_hours` | INTEGER | NOT NULL, default 24 | Base SLA in hours (modified by priority) |

**SLA Computation Formula:**
```
sla_due_at = submitted_at + (sla_hours × priority_multiplier)

priority_multiplier = {
    "Critical": 0.5,   # e.g. 12h category → 6h deadline
    "High":     0.75,  # e.g. 12h category → 9h deadline
    "Medium":   1.0,   # e.g. 12h category → 12h deadline
    "Low":      1.5    # e.g. 12h category → 18h deadline
}
```

**Seeded Categories:**

| Category | Default Dept | Base SLA (hrs) |
|---|---|---|
| Billing Error | Billing | 48 |
| Insurance Issue | Billing | 72 |
| Cleanliness | Facilities | 24 |
| Safety Hazard | Facilities | 8 |
| Bedside Manner | Clinical Care | 72 |
| Medication Error | Clinical Care | 12 |
| Wait Time | Patient Services | 48 |
| Staff Communication | Patient Services | 48 |
| Food Quality | Patient Services | 36 |
| Emergency Response | Emergency | 4 |

---

## Table: `cases`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INTEGER | PK, auto-increment, indexed | Unique case identifier |
| `title` | VARCHAR(300) | NOT NULL, indexed | Short summary of the complaint |
| `description` | TEXT | NOT NULL | Full patient-provided description |
| `patient_id` | INTEGER | FK → users.id, nullable | Set if authenticated patient; null if anonymous |
| `anonymous_token` | VARCHAR(100) | UNIQUE, nullable, indexed | UUID v4 for anonymous case tracking |
| `status` | VARCHAR(30) | default `SUBMITTED`, indexed | Workflow state (8 possible values) |
| `priority` | VARCHAR(20) | default `Medium`, indexed | `Low` \| `Medium` \| `High` \| `Critical` |
| `is_escalated` | BOOLEAN | default False, indexed | Manually set escalation flag |
| `category_id` | INTEGER | FK → categories.id, nullable | Links to complaint category |
| `department_id` | INTEGER | FK → departments.id, nullable, indexed | Responsible department |
| `assigned_to_id` | INTEGER | FK → users.id, nullable | Staff member handling the case |
| `sla_due_at` | DATETIME | nullable, indexed | Computed deadline for resolution |
| `incident_date` | DATETIME | nullable | When the incident occurred |
| `location` | VARCHAR(200) | nullable | Hospital location reference |
| `contact_preference` | VARCHAR(50) | default `in_app` | `in_app` \| `email` \| `phone` |
| `severity` | VARCHAR(20) | default `Medium` | `Low` \| `Medium` \| `High` \| `Critical` |
| `resolution_summary` | TEXT | nullable | Required when moving to CLOSED status |
| `closure_note` | TEXT | nullable | Internal staff-only closure notes |
| `satisfaction_rating` | INTEGER | nullable | Patient CSAT score 1–5 (post-closure) |
| `satisfaction_comment` | TEXT | nullable | Patient's optional feedback comment |
| `created_at` | DATETIME | default UTC now, indexed | When case was submitted |
| `updated_at` | DATETIME | default UTC now, auto-updated | Last modification timestamp |
| `resolved_at` | DATETIME | nullable | Timestamp of RESOLVED transition |
| `closed_at` | DATETIME | nullable | Timestamp of CLOSED transition |
| `first_response_at` | DATETIME | nullable | When first staff message/assignment happened |

**Composite Indexes:**
```sql
CREATE INDEX ix_cases_status_priority ON cases (status, priority);
CREATE INDEX ix_cases_dept_status     ON cases (department_id, status);
CREATE INDEX ix_cases_sla_status      ON cases (sla_due_at, status);
```

**SLA Status Computation Logic (in code):**
```python
def _get_sla_status(case):
    if not case.sla_due_at:       return None
    if status in CLOSED_STATUSES: return "completed"
    if now > sla:                 return "breached"
    if remaining_hours < 4:       return "at_risk"
    return "on_track"
```

---

## Table: `case_messages`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INTEGER | PK, auto-increment | Unique message identifier |
| `case_id` | INTEGER | FK → cases.id, NOT NULL, indexed | Parent case |
| `user_id` | INTEGER | FK → users.id, nullable | Author (null for system messages) |
| `message` | TEXT | NOT NULL | Message body (max 5000 chars via DTO) |
| `is_internal` | BOOLEAN | default False | If True, hidden from patients in frontend |
| `created_at` | DATETIME | default UTC now | Message timestamp |

> **Security Note:** `is_internal=True` messages are filtered server-side in `GET /cases/{id}/messages` when the requester is a Patient. The frontend never receives these records.

---

## Table: `case_events`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INTEGER | PK, auto-increment | Unique event identifier |
| `case_id` | INTEGER | FK → cases.id, NOT NULL, indexed | Parent case |
| `user_id` | INTEGER | FK → users.id, nullable | Actor (null for system-generated events) |
| `action` | VARCHAR(100) | NOT NULL | Human-readable action label |
| `old_state` | VARCHAR(30) | nullable | Previous case status |
| `new_state` | VARCHAR(30) | nullable | New case status |
| `details` | TEXT | nullable | Additional context about the change |
| `created_at` | DATETIME | default UTC now, indexed | When the event occurred |

> **Immutability Contract:** This table is **append-only**. Events are never updated or deleted. It serves as the legal audit trail for compliance purposes.

**Action Labels Used in Codebase:**
- `"Case Created"` — on initial submission
- `"Case Updated"` — on status or field changes
- `"Message Added"` — on new patient/staff message
- `"Internal Note Added"` — on internal message
- `"Case Escalated"` — on is_escalated change
- `"Satisfaction Rating Submitted"` — on CSAT submission

---

## Table: `attachments`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INTEGER | PK, auto-increment | Unique attachment identifier |
| `case_id` | INTEGER | FK → cases.id, NOT NULL, indexed | Parent case |
| `user_id` | INTEGER | FK → users.id, nullable | Uploader |
| `filename` | VARCHAR(255) | NOT NULL | Server-side stored filename (UUID-based) |
| `original_filename` | VARCHAR(255) | NOT NULL | Patient's original file name for display |
| `content_type` | VARCHAR(100) | NOT NULL | MIME type e.g. `image/png`, `application/pdf` |
| `size_bytes` | INTEGER | NOT NULL | File size for display and storage tracking |
| `created_at` | DATETIME | default UTC now | Upload timestamp |

---

## Table: `notifications`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INTEGER | PK, auto-increment | Unique notification identifier |
| `user_id` | INTEGER | FK → users.id, NOT NULL, indexed | Notification recipient |
| `title` | VARCHAR(200) | NOT NULL | Short notification heading |
| `message` | TEXT | NOT NULL | Full notification body |
| `link` | VARCHAR(300) | nullable | Frontend route to navigate to (e.g. `/case/5`) |
| `is_read` | BOOLEAN | default False | Read/unread state |
| `created_at` | DATETIME | default UTC now | When notification was generated |

**Automated Notification Triggers:**
| Event | Recipients |
|---|---|
| New case submitted | All active Triage users |
| Case assigned to staff member | The specific staff member |
| Case status → RESOLVED, CLOSED, ACTION_REQUIRED | The case's patient |
| Case escalated | All active Manager and Admin users |
| Staff replies on a case | The case's patient |
| Patient replies on a case | The assigned staff member |

---

## Entity Relationship Overview

```mermaid
erDiagram
    users {
        int id PK
        string name
        string email
        string role
        int department_id FK
    }
    departments {
        int id PK
        string name
    }
    categories {
        int id PK
        string name
        int default_department_id FK
        int sla_hours
    }
    cases {
        int id PK
        int patient_id FK
        int assigned_to_id FK
        int category_id FK
        int department_id FK
        string status
        string priority
        bool is_escalated
        int satisfaction_rating
        datetime sla_due_at
    }
    case_messages {
        int id PK
        int case_id FK
        int user_id FK
        bool is_internal
    }
    case_events {
        int id PK
        int case_id FK
        int user_id FK
        string action
    }
    attachments {
        int id PK
        int case_id FK
    }
    notifications {
        int id PK
        int user_id FK
        bool is_read
    }

    users ||--o{ cases : "submits (patient_id)"
    users ||--o{ cases : "handles (assigned_to_id)"
    users }o--|| departments : "belongs to"
    departments ||--o{ categories : "default for"
    departments ||--o{ cases : "responsible for"
    categories ||--o{ cases : "classifies"
    cases ||--o{ case_messages : "has messages"
    cases ||--o{ case_events : "audit trail"
    cases ||--o{ attachments : "has attachments"
    users ||--o{ notifications : "receives"
```

# UML Class Diagram — Patient Voice System

## Complete Domain Model

This class diagram represents **every entity, attribute, method, and relationship** present in `backend/app/models/domain.py` and the supporting service/schema layers. It is the authoritative technical model of the system's data layer.

---

```mermaid
classDiagram

    %% ─────────── Core Domain Entities ───────────

    class User {
        +int id  PK
        +str name  [max 120]
        +str email  [unique, max 255]
        +str hashed_password
        +str role  [Admin|Manager|Triage|Staff|Patient|Auditor]
        +int department_id  FK nullable
        +str status  [active|inactive|suspended]
        +datetime created_at
        ──
        +verify_password(plain) bool
        +is_active() bool
    }

    class Department {
        +int id  PK
        +str name  [unique, max 100]
        +str description  [max 500]
        ──
        +get_staff_count() int
    }

    class Category {
        +int id  PK
        +str name  [unique, max 100]
        +int default_department_id  FK nullable
        +int sla_hours  [default 24]
        ──
        +compute_sla(priority) datetime
    }

    class Case {
        +int id  PK
        +str title  [max 300, indexed]
        +str description  [Text]
        +int patient_id  FK nullable
        +str anonymous_token  [unique, nullable]
        ──
        +str status  [SUBMITTED|ACKNOWLEDGED|IN_REVIEW|ACTION_REQUIRED|RESOLVED|CLOSED|REOPENED|REJECTED]
        +str priority  [Low|Medium|High|Critical]
        +bool is_escalated  [default False]
        ──
        +int category_id  FK nullable
        +int department_id  FK nullable, indexed
        +int assigned_to_id  FK nullable
        ──
        +datetime sla_due_at  nullable, indexed
        ──
        +datetime incident_date  nullable
        +str location  [max 200]
        +str contact_preference  [in_app|email|phone]
        +str severity  [Low|Medium|High|Critical]
        ──
        +str resolution_summary  nullable
        +str closure_note  nullable
        +int satisfaction_rating  nullable [1-5]
        +str satisfaction_comment  nullable
        ──
        +datetime created_at  indexed
        +datetime updated_at
        +datetime resolved_at  nullable
        +datetime closed_at  nullable
        +datetime first_response_at  nullable
        ──
        +get_sla_status() str
        +is_sla_breached() bool
        +transition_to(new_status, actor) void
    }

    class CaseMessage {
        +int id  PK
        +int case_id  FK, indexed
        +int user_id  FK nullable
        +str message  [Text]
        +bool is_internal  [default False]
        +datetime created_at
    }

    class CaseEvent {
        +int id  PK
        +int case_id  FK, indexed
        +int user_id  FK nullable
        +str action  [max 100]
        +str old_state  nullable
        +str new_state  nullable
        +str details  nullable Text
        +datetime created_at  indexed
        %%note: Immutable audit record. Never updated, only inserted.
    }

    class Attachment {
        +int id  PK
        +int case_id  FK, indexed
        +int user_id  FK nullable
        +str filename  [server-side UUID name]
        +str original_filename  [patient's filename]
        +str content_type  [MIME type]
        +int size_bytes
        +datetime created_at
    }

    class Notification {
        +int id  PK
        +int user_id  FK, indexed
        +str title  [max 200]
        +str message  [Text]
        +str link  nullable [max 300]
        +bool is_read  [default False]
        +datetime created_at
    }

    %% ─────────── Relationships ───────────

    User "1" --> "0..*" Case : submits (patient_id)
    User "1" --> "0..*" Case : assigned_to (assigned_to_id)
    User "0..*" --> "0..1" Department : belongs_to (department_id)
    User "1" --> "0..*" Notification : receives

    Department "1" --> "0..*" Category : has default categories
    Department "1" --> "0..*" Case : handles
    Department "1" --> "0..*" User : employs

    Category "1" --> "0..*" Case : classifies

    Case "1" --> "0..*" CaseMessage : has
    Case "1" --> "0..*" CaseEvent : audit_trail
    Case "1" --> "0..*" Attachment : attachments
```

---

## Security & Service Layer Classes

```mermaid
classDiagram

    class SecurityService {
        <<service>>
        +SECRET_KEY str
        +ALGORITHM str [HS256]
        +ACCESS_TOKEN_EXPIRE_MINUTES int [60]
        ──
        +create_access_token(data, expires_delta) str
        +verify_token(token) TokenPayload
        +get_password_hash(password) str
        +verify_password(plain, hashed) bool
    }

    class AuthRouter {
        <<router>>
        +POST /auth/register(PatientRegister) UserResponse
        +POST /auth/login(form_data) Token
        +GET /auth/me(token) UserResponse
    }

    class CasesRouter {
        <<router>>
        +POST /cases/ (CaseSubmit) CaseResponse
        +GET /cases/ (filters, pagination) CaseListResponse
        +GET /cases/track/{token} CaseResponse
        +GET /cases/{id} CaseResponse
        +PATCH /cases/{id} (CaseUpdate) CaseResponse
        +POST /cases/{id}/messages (MessageCreate) MessageResponse
        +GET /cases/{id}/messages list~MessageResponse~
        +GET /cases/{id}/events list~EventResponse~
        +POST /cases/{id}/satisfaction (CSATSubmit) CaseResponse
    }

    class AnalyticsRouter {
        <<router>>
        +GET /analytics/dashboard AnalyticsDashboard
        +GET /analytics/metrics AnalyticsSummary
        +GET /analytics/audit-log dict
        +GET /analytics/export StreamingResponse [CSV]
    }

    class UsersRouter {
        <<router>>
        +GET /users/ list~UserResponse~
        +POST /users/ (UserCreate) UserResponse
        +PATCH /users/{id} (UserUpdate) UserResponse
        +DELETE /users/{id} void
    }

    class DependencyInjection {
        <<deps>>
        +get_db() Session
        +get_current_user(token) User
        +get_optional_user(token) User|None
        +require_role(roles) Callable
    }

    class RateLimiter {
        <<middleware>>
        +SlowAPI limiter
        +limit "10/minute" on auth routes
    }

    SecurityService <.. AuthRouter : uses
    DependencyInjection <.. CasesRouter : injects
    DependencyInjection <.. AnalyticsRouter : injects
    DependencyInjection <.. UsersRouter : injects
    RateLimiter <.. AuthRouter : protected_by
```

---

## Pydantic DTO Class Diagram

```mermaid
classDiagram

    class PatientRegister {
        +str name  [min 1, max 120]
        +str email  [min 5, max 255]
        +str password  [min 6, max 128]
    }

    class UserCreate {
        +str name
        +str email
        +str password
        +str role  [pattern validated]
        +int department_id  optional
    }

    class UserResponse {
        +int id
        +str name
        +str email
        +str role
        +int department_id
        +str status
        +datetime created_at
    }

    class CaseSubmit {
        +str title  [min 3, max 300]
        +str description  [min 10, max 5000]
        +int category_id  optional
        +int department_id  optional
        +str priority  [Low|Medium|High|Critical]
        +datetime incident_date  optional
        +str location  optional
        +str contact_preference  [in_app|email|phone]
        +str severity  [Low|Medium|High|Critical]
    }

    class CaseUpdate {
        +str status  optional
        +str priority  optional
        +int category_id  optional
        +int department_id  optional
        +int assigned_to_id  optional
        +bool is_escalated  optional
        +str resolution_summary  optional
        +str closure_note  optional
    }

    class CSATSubmit {
        +int satisfaction_rating  [ge=1, le=5]
        +str satisfaction_comment  optional [max 1000]
    }

    class CaseResponse {
        +int id
        +str title
        +str description
        +str status
        +str priority
        +bool is_escalated
        +datetime created_at
        +datetime updated_at
        +datetime sla_due_at  optional
        +int category_id  optional
        +int department_id  optional
        +int assigned_to_id  optional
        +int patient_id  optional
        +str anonymous_token  optional
        +str resolution_summary  optional
        +str closure_note  optional
        +int satisfaction_rating  optional
        +str satisfaction_comment  optional
        +datetime resolved_at  optional
        +datetime closed_at  optional
        +datetime first_response_at  optional
        ── Computed fields ──
        +str category_name  optional
        +str department_name  optional
        +str assigned_to_name  optional
        +str patient_name  optional
        +str sla_status  [on_track|at_risk|breached|completed]
    }

    class AnalyticsSummary {
        +int total_cases
        +int open_cases
        +int closed_cases
        +int resolved_cases
        +int escalated_cases
        +int sla_breached_cases
        +float average_resolution_hours  optional
        +float average_first_response_hours  optional
        +float sla_breach_rate  optional
        +float average_satisfaction_score  optional
    }

    class AnalyticsDashboard {
        +AnalyticsSummary summary
        +list~CategoryBreakdown~ cases_by_category
        +list~DepartmentBreakdown~ cases_by_department
        +list~TimeSeriesPoint~ cases_over_time
        +dict status_distribution
    }

    AnalyticsDashboard *-- AnalyticsSummary
```

---

## State Machine: Case Lifecycle

```mermaid
stateDiagram-v2
    [*] --> SUBMITTED : Patient submits
    SUBMITTED --> ACKNOWLEDGED : Triage/Staff
    SUBMITTED --> REJECTED : Triage/Admin
    SUBMITTED --> IN_REVIEW : Triage/Staff (skip)
    ACKNOWLEDGED --> IN_REVIEW : Triage/Staff
    ACKNOWLEDGED --> REJECTED : Triage/Admin
    IN_REVIEW --> ACTION_REQUIRED : Staff (needs patient input)
    IN_REVIEW --> RESOLVED : Staff/Manager
    IN_REVIEW --> REJECTED : Triage/Admin
    ACTION_REQUIRED --> IN_REVIEW : Staff
    ACTION_REQUIRED --> RESOLVED : Staff/Manager
    RESOLVED --> CLOSED : Manager/Admin (requires resolution_summary)
    RESOLVED --> REOPENED : Patient/Manager/Admin
    CLOSED --> REOPENED : Patient/Manager/Admin
    REJECTED --> REOPENED : Patient/Manager/Admin
    REOPENED --> IN_REVIEW : Staff/Triage
    REOPENED --> ACTION_REQUIRED : Staff/Triage
    CLOSED --> [*]
```

---

## Database Index Strategy

| Table | Index Name | Columns | Purpose |
|---|---|---|---|
| `users` | `ix_users_email` | `email` | Unique login lookup |
| `users` | `ix_users_name` | `name` | Search by name |
| `cases` | `ix_cases_status_priority` | `status, priority` | Staff inbox queries |
| `cases` | `ix_cases_dept_status` | `department_id, status` | Dept-scoped filtering |
| `cases` | `ix_cases_sla_status` | `sla_due_at, status` | SLA breach monitoring |
| `cases` | `ix_cases_created_at` | `created_at` | Time-series analytics |
| `case_events` | `ix_case_events_case_id` | `case_id` | Audit trail per case |
| `notifications` | `ix_notifications_user_id` | `user_id` | Per-user notification fetch |

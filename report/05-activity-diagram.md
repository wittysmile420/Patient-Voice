# Activity Diagram — Patient Voice System

## Overview

These activity diagrams model the detailed decision logic and parallel flows for key system workflows. They map directly to the business logic implemented in `backend/app/routers/cases.py` and `backend/app/services/deps.py`.

---

## Activity 1: Full Case Submission Workflow

```mermaid
flowchart TD
    A([Patient Opens Submit Page]) --> B{Is user\nauthenticated?}
    B -- Yes, Patient role --> C[Bind patient_id to case]
    B -- Anonymous --> D[Generate UUID anonymous_token]
    C --> E[Validate CaseSubmit DTO]
    D --> E
    E --> F{Validation\npassed?}
    F -- No --> G[Return 422 Validation Error]
    G --> A
    F -- Yes --> H{category_id\nprovided?}
    H -- Yes --> I[Lookup Category from DB]
    I --> J{Category\nfound?}
    J -- Yes --> K[Set category_id on case]
    K --> L[Compute SLA due date]
    L --> M["SLA = now + sla_hours × priority_multiplier\n(Critical=0.5, High=0.75, Medium=1.0, Low=1.5)"]
    J -- No --> N[Continue without category]
    H -- No --> N
    N --> O[INSERT case into DB]
    M --> O
    O --> P[CREATE CaseEvent: 'Case Created']
    P --> Q[QUERY active Triage users]
    Q --> R[INSERT Notification for each Triage user]
    R --> S[DB COMMIT]
    S --> T[Return 201 CaseResponse]
    T --> U{Anonymous\nsubmission?}
    U -- Yes --> V[Display tracking token to user]
    U -- No --> W[Navigate to Case Detail page]
```

---

## Activity 2: State Transition Validation Logic

```mermaid
flowchart TD
    A([Staff/Manager clicks status button]) --> B[PATCH /cases/id called]
    B --> C[Authenticate JWT token]
    C --> D{Token valid?}
    D -- No --> E[401 Unauthorized]
    D -- Yes --> F[Load case from DB]
    F --> G{Case exists?}
    G -- No --> H[404 Not Found]
    G -- Yes --> I{User role = Patient?}
    I -- Yes --> J{case.patient_id\n== current_user.id?}
    J -- No --> K[403 Forbidden]
    J -- Yes --> L{Requested status\n== REOPENED?}
    L -- No --> M[403 Only patients can reopen]
    L -- Yes --> N[Allow status change only]
    I -- No --> O[Check VALID_TRANSITIONS table]
    N --> O
    O --> P{new_status in\nVALID_TRANSITIONS\ncurrent_status?}
    P -- No --> Q["400 Invalid transition\ne.g. CLOSED → SUBMITTED not allowed"]
    P -- Yes --> R[Check TRANSITION_ROLES table]
    R --> S{user.role in\nallowed roles\nfor new_status?}
    S -- No --> T["403 Role cannot perform this transition\ne.g. Staff cannot CLOSE"]
    S -- Yes --> U{new_status == CLOSED?}
    U -- Yes --> V{resolution_summary\nprovided or already set?}
    V -- No --> W[400 Resolution summary required]
    V -- Yes --> X[Update case, set closed_at]
    U -- No --> X
    X --> Y[Write CaseEvent audit record]
    Y --> Z{Patient exists\nand status is notable?}
    Z -- Yes --> AA[Create Notification for patient]
    Z -- No --> AB[DB COMMIT]
    AA --> AB
    AB --> AC[Return updated CaseResponse]
```

---

## Activity 3: RBAC Enforcement for List Cases

```mermaid
flowchart TD
    A([GET /cases/ called]) --> B[Extract JWT from Authorization header]
    B --> C{Token present?}
    C -- No --> D[401 Missing credentials]
    C -- Yes --> E[Decode JWT → sub=user_id, role]
    E --> F{Signature valid\nand not expired?}
    F -- No --> G[401 Token invalid or expired]
    F -- Yes --> H[Load User from DB by sub]
    H --> I{User.status\n== active?}
    I -- No --> J[403 Account suspended]
    I -- Yes --> K{User.role?}
    K -- Patient --> L[Filter: cases.patient_id = user.id]
    K -- Staff --> M[Filter: cases.department_id = user.department_id]
    K -- "Triage/Manager/Admin/Auditor" --> N[No row-level filter - see all]
    L --> O[Apply additional query filters]
    M --> O
    N --> O
    O --> P{status filter?}
    P -- Yes --> Q[AND status = filter]
    P -- No --> R{priority filter?}
    Q --> R
    R -- Yes --> S[AND priority = filter]
    R -- No --> T{search term?}
    S --> T
    T -- Yes --> U[AND title ILIKE %term% OR desc ILIKE %term%]
    T -- No --> V{sla_risk filter?}
    U --> V
    V -- breached --> W[AND sla_due_at < now AND status NOT IN closed states]
    V -- at_risk --> X[AND sla_due_at BETWEEN now AND now+4h]
    V -- No --> Y[Execute query with pagination]
    W --> Y
    X --> Y
    Y --> Z[Return CaseListResponse with total count]
```

---

## Activity 4: CSAT Rating Submission

```mermaid
flowchart TD
    A([Patient clicks Submit Rating]) --> B[POST /cases/id/satisfaction]
    B --> C[Authenticate JWT → current_user]
    C --> D{current_user.role\n== Patient?}
    D -- No --> E[403 Only patients can rate]
    D -- Yes --> F[Load case from DB]
    F --> G{case.patient_id\n== current_user.id?}
    G -- No --> H[403 Not your case]
    G -- Yes --> I{case.status\n== CLOSED?}
    I -- No --> J[400 Case must be CLOSED to rate]
    I -- Yes --> K{case.satisfaction_rating\nis None?}
    K -- No --> L[400 Already rated]
    K -- Yes --> M[Validate CSATSubmit DTO]
    M --> N{1 <= rating <= 5?}
    N -- No --> O[422 Validation Error]
    N -- Yes --> P[UPDATE cases SET satisfaction_rating, satisfaction_comment]
    P --> Q[INSERT CaseEvent 'Satisfaction Rating Submitted']
    Q --> R[DB COMMIT]
    R --> S[Return updated CaseResponse]
    S --> T[Frontend shows Thank You message]
    T --> U[Dashboard re-calculates avg CSAT]
```

---

## Activity 5: Analytics Dashboard Computation

```mermaid
flowchart TD
    A([Manager opens Dashboard]) --> B[GET /analytics/dashboard]
    B --> C{Role in Admin/Manager/Triage?}
    C -- No --> D[403 Forbidden]
    C -- Yes --> E[Count all cases → total]
    E --> F[Count open statuses → open_cases]
    F --> G[Count RESOLVED → resolved_cases]
    G --> H[Count CLOSED → closed_cases]
    H --> I[Count is_escalated=True → escalated_cases]
    I --> J[Count SLA breached and still open → sla_breached]
    J --> K[Load all cases with resolved_at set]
    K --> L["avg_resolution = sum(resolved_at - created_at) / count"]
    L --> M[Load all cases with first_response_at set]
    M --> N["avg_first_response = sum(first_resp - created_at) / count"]
    N --> O[Count cases with SLA set → cases_with_sla]
    O --> P[Count all cases that breached → total_breached]
    P --> Q["breach_rate = (total_breached / cases_with_sla) × 100"]
    Q --> R[Load cases with satisfaction_rating set]
    R --> S["avg_csat = sum(ratings) / count(rated)"]
    S --> T[GROUP BY category → category breakdown]
    T --> U[GROUP BY department → dept breakdown]
    U --> V[Load last 30 days, group by day → time series]
    V --> W[Count each status → status distribution]
    W --> X[Assemble AnalyticsDashboard response]
    X --> Y[Return JSON to frontend]
```

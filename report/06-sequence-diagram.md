# UML Sequence Diagrams — Patient Voice System

## Overview
All diagrams below trace the exact code paths through the system. Participants map directly to source files:
- **Browser** → `frontend/src/pages/*.jsx`
- **API** → `backend/app/routers/*.py`
- **Deps** → `backend/app/services/deps.py`
- **SecuritySvc** → `backend/app/core/security.py`
- **DB (SQLite)** → `backend/app/models/domain.py` via SQLAlchemy

---

## Sequence 1: Patient Registration

```mermaid
sequenceDiagram
    autonumber
    actor Patient
    participant Auth as Auth.jsx (frontend)
    participant API as POST /auth/register
    participant DB as SQLite DB

    Patient->>Auth: Fills name, email, password, clicks Register
    Auth->>API: POST /auth/register {name, email, password}
    API->>API: Validate PatientRegister DTO (min/max lengths)
    API->>DB: SELECT user WHERE email = ?
    DB-->>API: None (email not taken)
    API->>API: bcrypt.hash(password) → hashed_password
    API->>DB: INSERT INTO users (name, email, hashed_password, role="Patient")
    DB-->>API: User(id=N)
    API-->>Auth: 201 UserResponse {id, name, email, role, status}
    Auth->>Auth: Navigate to /auth (login tab)
    Auth-->>Patient: "Registration successful" toast
```

---

## Sequence 2: Patient Login & JWT Token Generation

```mermaid
sequenceDiagram
    autonumber
    actor Patient
    participant Auth as Auth.jsx (frontend)
    participant API as POST /auth/login
    participant Sec as SecurityService
    participant DB as SQLite DB
    participant Ctx as AuthContext.jsx

    Patient->>Auth: Enters email, password, clicks Login
    Auth->>API: POST /auth/login (OAuth2 form: username=email, password=pw)
    API->>DB: SELECT * FROM users WHERE email = ?
    DB-->>API: User row
    API->>Sec: verify_password(plain, hashed)
    Sec-->>API: True
    API->>Sec: create_access_token({sub: user.id, role: user.role})
    Sec->>Sec: jwt.encode(payload, SECRET_KEY, algorithm="HS256")
    Sec-->>API: JWT string (expires in 60 min)
    API-->>Auth: 200 {access_token, token_type: "bearer"}
    Auth->>Ctx: setToken(access_token)
    Ctx->>Ctx: localStorage.setItem("token", token)
    Ctx->>API: GET /auth/me (Authorization: Bearer <token>)
    API->>Sec: verify_token(token) → {sub, role}
    Sec-->>API: TokenPayload
    API->>DB: SELECT * FROM users WHERE id = sub
    DB-->>API: User
    API-->>Ctx: UserResponse
    Ctx->>Ctx: setUser(userData)
    Auth-->>Patient: Redirect to role-based homepage
```

---

## Sequence 3: Authenticated Patient Submits a Case

```mermaid
sequenceDiagram
    autonumber
    actor Patient
    participant SC as SubmitCase.jsx
    participant API as POST /cases/
    participant Deps as DependencyInjection
    participant DB as SQLite DB

    Patient->>SC: Fills form: title, description, category, priority
    SC->>API: POST /cases/ {CaseSubmit payload} + Bearer token
    API->>Deps: get_optional_user(token)
    Deps->>DB: SELECT user WHERE id = token.sub
    DB-->>Deps: User(role=Patient)
    Deps-->>API: current_user = Patient
    API->>API: Validate CaseSubmit DTO
    API->>DB: SELECT category WHERE id = category_id
    DB-->>API: Category(sla_hours=48)
    API->>API: Compute SLA: sla_due_at = now + (48h × priority_multiplier)
    Note right of API: multipliers: Critical=0.5, High=0.75, Medium=1.0, Low=1.5
    API->>DB: INSERT INTO cases (title, desc, patient_id, status=SUBMITTED, sla_due_at, ...)
    DB-->>API: Case(id=N)
    API->>DB: INSERT INTO case_events (action="Case Created", new_state=SUBMITTED)
    API->>DB: SELECT users WHERE role=Triage AND status=active
    DB-->>API: [triage_user_1, triage_user_2]
    loop For each Triage user
        API->>DB: INSERT INTO notifications (user_id, title="New Case Submitted", link="/case/N")
    end
    DB-->>API: OK
    API-->>SC: 201 CaseResponse {id, status, anonymous_token=null, sla_due_at, ...}
    SC->>SC: navigate(/case/N, {state: {justSubmitted: true}})
    SC-->>Patient: Show case detail with success banner
```

---

## Sequence 4: Staff Performs a State Transition (SUBMITTED → IN_REVIEW)

```mermaid
sequenceDiagram
    autonumber
    actor Staff
    participant SI as StaffInbox.jsx
    participant CD as CaseDetail.jsx
    participant API as PATCH /cases/{id}
    participant Deps as DependencyInjection
    participant DB as SQLite DB

    Staff->>SI: Views case list, clicks on Case #N
    SI->>CD: navigate(/case/N)
    CD->>API: GET /cases/N (Authorization: Bearer <token>)
    API->>Deps: get_current_user(token) → Staff user
    API->>DB: SELECT * FROM cases WHERE id=N
    DB-->>API: Case(status=SUBMITTED)
    API->>API: RBAC check: Staff.dept_id == Case.dept_id? → OK
    API-->>CD: CaseResponse with enriched fields
    CD-->>Staff: Displays case with "Mark In Review" button

    Staff->>CD: Clicks "Mark In Review"
    CD->>API: PATCH /cases/N {status: "IN_REVIEW"}
    API->>Deps: get_current_user(token) → Staff
    API->>DB: SELECT case WHERE id=N
    DB-->>API: Case(status=SUBMITTED)
    API->>API: VALID_TRANSITIONS["SUBMITTED"] → ["ACKNOWLEDGED", "IN_REVIEW", "REJECTED"]
    Note right of API: "IN_REVIEW" is valid ✓
    API->>API: TRANSITION_ROLES["IN_REVIEW"] → ["Triage","Staff","Manager","Admin"]
    Note right of API: Staff role is allowed ✓
    API->>DB: UPDATE cases SET status="IN_REVIEW", updated_at=now WHERE id=N
    API->>DB: INSERT INTO case_events (action="Case Updated", old="SUBMITTED", new="IN_REVIEW")
    DB-->>API: OK
    API-->>CD: 200 CaseResponse {status: "IN_REVIEW"}
    CD-->>Staff: UI refreshes showing IN_REVIEW badge
```

---

## Sequence 5: Manager Closes a Case

```mermaid
sequenceDiagram
    autonumber
    actor Manager
    participant CD as CaseDetail.jsx
    participant API as PATCH /cases/{id}
    participant DB as SQLite DB

    Manager->>CD: Clicks "Close Case" on RESOLVED case
    CD->>API: PATCH /cases/N {status:"CLOSED", resolution_summary:"Fixed billing error"}
    API->>DB: SELECT case WHERE id=N
    DB-->>API: Case(status=RESOLVED)
    API->>API: Validate: RESOLVED → CLOSED is valid transition ✓
    API->>API: role=Manager in TRANSITION_ROLES["CLOSED"] ✓
    API->>API: resolution_summary provided ✓ (required for CLOSED)
    API->>DB: UPDATE cases SET status=CLOSED, closed_at=now, resolution_summary=...
    API->>DB: INSERT INTO case_messages (message="Resolution: ...", is_internal=False)
    API->>DB: INSERT INTO case_events (action="Case Updated", old=RESOLVED, new=CLOSED)
    opt Patient exists
        API->>DB: INSERT INTO notifications (user_id=patient.id, title="Case #N Updated", msg="Status → CLOSED")
    end
    DB-->>API: OK
    API-->>CD: 200 CaseResponse {status: "CLOSED", closed_at: "..."}
    CD-->>Manager: Displays StarRating widget for patient (if viewing as patient)
```

---

## Sequence 6: Patient Submits a CSAT Rating

```mermaid
sequenceDiagram
    autonumber
    actor Patient
    participant CD as CaseDetail.jsx
    participant SR as StarRating component
    participant API as POST /cases/{id}/satisfaction
    participant DB as SQLite DB

    Patient->>CD: Navigates to CLOSED case
    CD->>API: GET /cases/N
    API-->>CD: CaseResponse {status: "CLOSED", satisfaction_rating: null}
    CD->>SR: Renders StarRating widget (because rating is null)

    Patient->>SR: Hovers over star 4, clicks (rating=4)
    Patient->>SR: Types comment "Great follow-up"
    Patient->>SR: Clicks "Submit Rating"
    SR->>API: POST /cases/N/satisfaction {satisfaction_rating: 4, satisfaction_comment: "..."}
    API->>DB: SELECT case WHERE id=N
    DB-->>API: Case(status=CLOSED, patient_id=P, satisfaction_rating=null)
    API->>API: current_user.role == "Patient" ✓
    API->>API: case.patient_id == current_user.id ✓
    API->>API: case.status == "CLOSED" ✓
    API->>API: case.satisfaction_rating is None ✓ (not already rated)
    API->>DB: UPDATE cases SET satisfaction_rating=4, satisfaction_comment="..." WHERE id=N
    API->>DB: INSERT INTO case_events (action="Satisfaction Rating Submitted", details="Rating: 4/5")
    DB-->>API: OK
    API-->>SR: 200 CaseResponse {satisfaction_rating: 4}
    SR->>SR: setSubmitted(true) → shows "Thank you" message
    CD->>CD: fetchCase() → re-renders with rating displayed
```

---

## Sequence 7: Manager Exports Case Report as CSV

```mermaid
sequenceDiagram
    autonumber
    actor Manager
    participant MD as ManagerDashboard.jsx
    participant API as GET /analytics/export
    participant Deps as DependencyInjection
    participant DB as SQLite DB

    Manager->>MD: Clicks "Export CSV" button
    MD->>API: GET /analytics/export (Authorization: Bearer <token>)
    API->>Deps: require_role(["Admin","Manager"])
    Deps-->>API: Manager authorized ✓
    API->>DB: SELECT all cases ORDER BY created_at DESC
    DB-->>API: List of Case objects (with relationships loaded)
    API->>API: Build csv.writer output in io.StringIO buffer
    loop For each case
        API->>API: Write row: [id, title, status, priority, dept.name, category.name, csat, ...]
    end
    API->>API: output.seek(0)
    API-->>MD: StreamingResponse (Content-Type: text/csv, Content-Disposition: attachment)
    MD->>MD: window.URL.createObjectURL(blob)
    MD->>MD: Create <a> tag, trigger .click(), remove tag
    MD-->>Manager: Browser downloads "patient_voice_cases.csv"
```

---

## Sequence 8: Rate Limiting on Auth Endpoints

```mermaid
sequenceDiagram
    autonumber
    actor Attacker
    participant RL as SlowAPI RateLimiter
    participant API as POST /auth/login

    Attacker->>RL: POST /auth/login (attempt 1)
    RL->>RL: Check rate: 1/10 requests in window
    RL-->>API: Allowed → proceed
    API-->>Attacker: 401 Incorrect credentials

    Attacker->>RL: POST /auth/login (attempt 2..10)
    RL->>RL: Check rate: within limit
    RL-->>API: Allowed
    API-->>Attacker: 401 Incorrect credentials

    Attacker->>RL: POST /auth/login (attempt 11)
    RL->>RL: Rate limit EXCEEDED (10/minute)
    RL-->>Attacker: 429 Too Many Requests (no API call made)
```

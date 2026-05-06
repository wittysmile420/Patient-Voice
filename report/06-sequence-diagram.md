# Sequence Diagram: Case Submission and Triage

This scenario depicts a patient submitting a case, the system calculating the SLA, and the triage staff responding.

```mermaid
sequenceDiagram
    autonumber
    actor Patient
    participant System as Patient Voice API
    participant DB as Database
    actor Triage as Triage Staff

    Patient->>System: POST /api/cases (title, desc, priority, category)
    activate System
    System->>DB: Query Category SLA Rules
    DB-->>System: Return SLA Hours
    System->>System: Calculate SLA Due Date
    System->>DB: Insert Case & CaseEvent (Audit Log)
    System->>DB: Create Notification for Triage
    System-->>Patient: 201 Created (Case ID / Token)
    deactivate System

    Triage->>System: GET /api/cases (inbox view)
    activate System
    System->>DB: Query open cases
    DB-->>System: Return list of cases
    System-->>Triage: 200 OK (Case list)
    deactivate System

    Triage->>System: PATCH /api/cases/{id} (status=IN_REVIEW, assign=Dept X)
    activate System
    System->>System: Validate Role & Transition Rules
    System->>DB: Update Case, Insert CaseEvent
    System-->>Triage: 200 OK (Updated Case)
    deactivate System

    Triage->>System: POST /api/cases/{id}/messages (is_internal=False)
    activate System
    System->>DB: Insert CaseMessage
    System->>DB: Create Notification for Patient
    System-->>Triage: 200 OK
    deactivate System
```

# Activity Diagram: Complaint Lifecycle

This diagram outlines the workflow of a case from submission to closure, including decision points for SLA breaches and escalations.

```mermaid
stateDiagram-v2
    [*] --> SUBMITTED : Patient Submits Case
    
    state "Intake / Triage" as Intake {
        SUBMITTED --> ACKNOWLEDGED : Triage Reviews
        ACKNOWLEDGED --> IN_REVIEW : Triage Assigns Dept
        SUBMITTED --> REJECTED : Invalid/Spam
    }

    state "Investigation" as Inv {
        IN_REVIEW --> ACTION_REQUIRED : Staff needs patient info
        ACTION_REQUIRED --> IN_REVIEW : Patient responds
    }

    state "SLA Check" as SLA {
        state if_state <<choice>>
        IN_REVIEW --> if_state : Time passes
        if_state --> ESCALATED : SLA Breached
        ESCALATED --> IN_REVIEW : Manager Reassigns
    }

    state "Resolution" as Res {
        IN_REVIEW --> RESOLVED : Staff fixes issue
        RESOLVED --> CLOSED : Manager confirms
    }

    REJECTED --> [*]
    CLOSED --> [*]

    CLOSED --> REOPENED : Patient Disputes
    REOPENED --> IN_REVIEW : Staff Investigates Again
```

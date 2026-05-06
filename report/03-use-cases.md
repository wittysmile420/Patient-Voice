# Use Cases

## Stakeholders

1. **Patients:** The individuals receiving care who encounter an issue, have a complaint, or wish to provide feedback.
2. **Patient Advocacy Office / Triage Team:** Hospital staff responsible for the initial review and routing of complaints to the correct department.
3. **Department Heads / Clinical Staff:** The personnel responsible for investigating specific complaints within their domain (e.g., Head of Radiology, Facilities Manager).
4. **Quality & Compliance Department (Managers/Auditors):** Executives and auditors who monitor hospital-wide trends, SLA adherence, and regulatory compliance.
5. **IT Administration:** The technical team responsible for maintaining system configuration (categories, users, SLAs).

## Actors and Goals

### Initiating Actors
* **Authenticated Patient**
  * *Goal:* Submit a complaint and track its resolution progress securely.
  * *Goal:* Communicate with staff regarding the issue.
* **Anonymous Patient**
  * *Goal:* Submit a sensitive complaint without revealing identity and track it via a token.
* **Triage Officer**
  * *Goal:* Review incoming complaints, assign priority, and route them to the correct department.
* **Department Staff**
  * *Goal:* Investigate assigned cases, communicate with the patient, and mark issues as resolved.
* **Manager / Quality Officer**
  * *Goal:* Oversee department workload, manually escalate stuck cases, review analytics, and officially close cases.
* **System Admin**
  * *Goal:* Add new staff users, define hospital departments, and configure category SLA rules.

### Participating Actors
* **The Software System (Patient Voice):** Automatically computes SLAs, fires breach escalations, logs audit trails, and generates analytics.

## Use Case Diagram

```mermaid
usecaseDiagram
  actor "Patient (Auth/Anon)" as Pat
  actor "Triage Officer" as Tri
  actor "Department Staff" as Stf
  actor "Manager" as Mgr
  actor "Admin" as Adm

  rectangle "Patient Voice System" {
    usecase "Submit Complaint (REQ-02,03)" as UC1
    usecase "Track Case Status (REQ-06)" as UC2
    usecase "Message Staff (REQ-10)" as UC3
    usecase "Triage & Assign Case (REQ-07,08)" as UC4
    usecase "Add Internal Note (REQ-11)" as UC5
    usecase "Resolve Case (REQ-16)" as UC6
    usecase "Close & Summarize (REQ-16)" as UC7
    usecase "View Analytics (REQ-22,23)" as UC8
    usecase "Manage Config (REQ-19,20)" as UC9
  }

  Pat --> UC1
  Pat --> UC2
  Pat --> UC3

  Tri --> UC4
  Tri --> UC5

  Stf --> UC5
  Stf --> UC6
  Stf --> UC3

  Mgr --> UC7
  Mgr --> UC8

  Adm --> UC9
```

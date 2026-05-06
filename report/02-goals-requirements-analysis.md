# Goals, Requirements, and Analysis

## Business Goals

* **G1. Improve Patient Experience and Trust**
  * **G1.1** Provide a transparent mechanism for patients to submit and track feedback.
  * **G1.2** Ensure patients receive timely updates on case progress.
* **G2. Enhance Operational Efficiency**
  * **G2.1** Centralize the intake and triage process to eliminate lost complaints.
  * **G2.2** Automate the routing of cases to appropriate departments.
  * **G2.3** Facilitate centralized communication between staff and patients.
* **G3. Enforce Accountability and Compliance**
  * **G3.1** Implement Service Level Agreements (SLAs) based on severity and category.
  * **G3.2** Automate escalations for SLA breaches.
  * **G3.3** Maintain an immutable audit log of all system actions.
* **G4. Drive Quality Improvement**
  * **G4.1** Provide real-time analytics on case volume, resolution times, and departmental performance.
  * **G4.2** Identify systemic issues through category tracking.

---

## Enumerated Functional Requirements

*Priority Weight Scale:*
* 5 = Critical MVP (Must have for basic operation)
* 4 = High (Essential for intended workflow)
* 3 = Medium (Important but workaround exists)
* 2 = Low (Enhancement)
* 1 = Nice-to-have

| ID | Priority | Description |
| :--- | :--- | :--- |
| REQ-01 | 5 | The system shall allow patients to register and authenticate securely. |
| REQ-02 | 5 | The system shall allow patients to submit a complaint/feedback case with title, description, priority, and category. |
| REQ-03 | 5 | The system shall allow anonymous case submissions and provide a unique tracking token. |
| REQ-04 | 5 | The system shall enforce Role-Based Access Control (RBAC) with Patient, Staff, Triage, Manager, and Admin roles. |
| REQ-05 | 5 | The system shall maintain a case workflow state machine (e.g., SUBMITTED, IN_REVIEW, RESOLVED, CLOSED). |
| REQ-06 | 5 | The system shall allow patients to view the status and timeline of their own cases. |
| REQ-07 | 4 | The system shall allow Triage staff to view all submitted cases in an inbox. |
| REQ-08 | 4 | The system shall allow Triage staff to assign a case to a specific department and staff member. |
| REQ-09 | 4 | The system shall allow staff to view cases assigned to their department. |
| REQ-10 | 5 | The system shall allow patients and staff to exchange messages within a case. |
| REQ-11 | 4 | The system shall allow staff to add "internal notes" to a case that are hidden from the patient. |
| REQ-12 | 5 | The system shall compute an SLA due date upon case creation based on category and priority. |
| REQ-13 | 4 | The system shall visually flag cases that are approaching or have breached their SLA. |
| REQ-14 | 4 | The system shall allow Managers or Triage to manually escalate a case. |
| REQ-15 | 4 | The system shall automatically record an immutable audit event for every status transition. |
| REQ-16 | 4 | The system shall require a text "resolution summary" when staff resolve or close a case. |
| REQ-17 | 3 | The system shall allow patients to reopen a CLOSED case if they are dissatisfied. |
| REQ-18 | 4 | The system shall prevent patients from modifying case metadata (priority, department) after submission. |
| REQ-19 | 5 | The system shall allow Admins to create, update, and delete Departments. |
| REQ-20 | 5 | The system shall allow Admins to create, update, and delete Categories and their SLA rules. |
| REQ-21 | 5 | The system shall allow Admins to manage User accounts and roles. |
| REQ-22 | 4 | The system shall provide an analytics dashboard for Managers showing total cases, open cases, and SLA breach count. |
| REQ-23 | 4 | The system shall provide dashboard charts showing cases grouped by department and category. |
| REQ-24 | 3 | The system shall calculate and display the average resolution time for closed cases. |
| REQ-25 | 3 | The system shall calculate and display the average time to first response. |
| REQ-26 | 3 | The system shall allow staff to filter the inbox by status, priority, and SLA risk. |
| REQ-27 | 3 | The system shall generate an in-app notification for a user when a message is added to their case. |
| REQ-28 | 3 | The system shall generate an in-app notification for a staff member when they are assigned a case. |

---

## Enumerated Non-functional Requirements

| ID | Priority | Description |
| :--- | :--- | :--- |
| REQ-29 | 5 | **Security:** The system shall hash all passwords using a strong algorithm (e.g., bcrypt) prior to database storage. |
| REQ-30 | 5 | **Security:** The API shall secure all endpoints (except login/register/anonymous tracking) requiring a valid JWT. |
| REQ-31 | 5 | **Privacy (IDOR Prevention):** The system shall strictly prevent patients from accessing cases via direct object reference (URL manipulation) unless they are the owner. |
| REQ-32 | 4 | **Auditability:** The system database shall never delete a CaseEvent (audit log); they must be immutable. |
| REQ-33 | 4 | **Performance:** The analytics dashboard aggregate queries shall load in under 2 seconds for datasets up to 100,000 cases. |
| REQ-34 | 4 | **Usability:** The frontend UI must be fully responsive, functioning correctly on desktop and mobile web browsers. |
| REQ-35 | 3 | **Maintainability:** The backend codebase must utilize a modular router structure separating concerns (Auth, Cases, Analytics). |
| REQ-36 | 3 | **Availability:** The application architecture must support horizontal scaling behind a load balancer. |

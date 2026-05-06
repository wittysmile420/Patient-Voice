# Implementation Report

## Chosen Stack
The chosen stack for this project is a **React (Vite) Frontend** paired with a **FastAPI (Python) Backend** and an **SQLite Database** (managed via SQLAlchemy).

* **Why FastAPI?** FastAPI provides exceptional performance, auto-generates OpenAPI documentation (fulfilling the requirement for API docs), and relies heavily on Python type hints and Pydantic. This creates a very strict, robust contract for DTOs and database models, reducing runtime errors.
* **Why React?** React allows for a highly modular component-based UI. Using Vite ensures fast build times without the bloat of older tools like CRA.
* **Why SQLite?** To fulfill the constraint of "clean clone with minimal prerequisites and no Docker," SQLite is ideal as it is a zero-configuration database that lives entirely within the repository filesystem but still supports the full relational schema and transactions required by SQLAlchemy.

## Architecture Overview
* **Frontend:** A Single Page Application (SPA) utilizing `react-router-dom` for navigation, `framer-motion` for smooth, modern UI transitions, and `axios` with interceptors for automatic JWT attachment. State is managed centrally via `AuthContext`.
* **Backend:** A monolithic REST API organized into domain-specific routers (`auth.py`, `cases.py`, `admin.py`, `analytics.py`).
* **Database Layer:** SQLAlchemy ORM handles the Object-Relational mapping, ensuring that complex queries (like joining Cases with Departments and Categories for analytics) remain abstracted and secure against SQL injection.

## Authentication & RBAC Approach
Authentication is handled via stateless **JSON Web Tokens (JWT)**. Passwords are never stored in plaintext; they are hashed using `bcrypt` via the `passlib` library.
Role-Based Access Control (RBAC) is strictly enforced **server-side** using FastAPI dependencies. For example, the `require_role(["Admin", "Manager"])` dependency ensures that even if a user manipulates the frontend UI to expose an admin button, the backend will reject the request with a `403 Forbidden` if the JWT payload does not contain the appropriate role.

## Workflow / State Machine
The case lifecycle is enforced by a state machine dictionary in `routers/cases.py`. 
Transitions (e.g., from `SUBMITTED` to `IN_REVIEW`) are validated against a strict allowed-list. Furthermore, transition permissions are checked against the user's role (e.g., a Patient cannot move a case to `CLOSED`, they can only move a closed case to `REOPENED`). Every successful metadata or state change automatically inserts an immutable `CaseEvent` record into the database to serve as the audit trail.

## SLA & Escalation Approach
When a case is created or its priority is changed, the backend computes the `sla_due_at` timestamp based on the Category's `sla_hours` combined with a Priority multiplier (e.g., Critical priority cuts the allowed time in half).
The frontend flags cases dynamically based on whether the current UTC time is approaching or has surpassed the SLA timestamp. Manual escalation is supported, allowing Managers to flag neglected cases.

## Analytics Approach
The analytics dashboard calculates metrics in real-time using SQLAlchemy aggregate functions (`func.count`, `.group_by()`). It calculates the average time to resolution by diffing `created_at` and `resolved_at` timestamps on closed cases.

---

## Screenshots

*(Note: Actual screenshots should be taken locally after running the application. Follow the placeholder instructions below).*

### 1. Patient Submission Form
* **What it shows:** The form where patients input their complaint details, severity, and category.
* **Role:** Patient (Logged in)
* **Scenario:** Submitting a new issue regarding wait times.
* **Requirements Met:** REQ-02

**[PLACEHOLDER: Insert image of /submit route here]**

### 2. Patient Tracking / Timeline Page
* **What it shows:** The case detail view showing the timeline of messages, the current status, and the SLA indicator.
* **Role:** Patient (Logged in)
* **Scenario:** Viewing an ongoing case.
* **Requirements Met:** REQ-06, REQ-10

**[PLACEHOLDER: Insert image of /case/{id} route here]**

### 3. Staff Triage Inbox
* **What it shows:** The inbox with filters for status and SLA breach.
* **Role:** Triage / Staff
* **Scenario:** Finding open cases that are at risk of breaching SLA.
* **Requirements Met:** REQ-07, REQ-13, REQ-26

**[PLACEHOLDER: Insert image of /inbox route here]**

### 4. Staff Case Detail & Internal Notes
* **What it shows:** Staff view of a case showing the "Internal Note" checkbox in the messaging UI.
* **Role:** Staff
* **Scenario:** Communicating with another department without notifying the patient.
* **Requirements Met:** REQ-11

**[PLACEHOLDER: Insert image of /case/{id} route (Staff View) here]**

### 5. Manager Analytics Dashboard
* **What it shows:** Four KPI cards (Total, Open, Resolved, SLA Breached) and breakdown tables.
* **Role:** Manager
* **Scenario:** Reviewing hospital-wide performance metrics.
* **Requirements Met:** REQ-22, REQ-23

**[PLACEHOLDER: Insert image of /dashboard route here]**

---

## Limitations & Future Work

**Current Limitations:**
* **Database Concurrency:** SQLite is used to satisfy the "no docker, easy clone" constraint. While fine for a capstone and moderate traffic, a true production environment with high concurrency would require migrating the SQLAlchemy URL to PostgreSQL.
* **File Attachments:** The backend schema includes an `Attachment` table, but the frontend file upload UI and secure S3/blob storage integration is currently omitted to keep the MVP focused on the core state machine and RBAC logic.
* **Automated Cron Jobs:** Currently, SLA breaches are calculated "on-the-fly" when queries are made. A background worker (like Celery) is needed to actively push notifications exactly when a breach occurs, rather than waiting for a user to load the page.

**Future Enhancements:**
* Email Integration (SendGrid) for external notifications.
* Export to CSV/PDF functionality for the audit log and analytics views.
* Natural Language Processing (NLP) to auto-categorize complaints based on the description text.

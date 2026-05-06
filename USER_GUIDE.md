# Patient Voice — Complete User Guide

> **A step-by-step guide for every role.** This document covers every feature of the Patient Voice system from the perspective of each user type. Follow your role's section to learn everything you can do on the platform.

---

## Table of Contents

1. [Getting Started — Everyone](#1-getting-started--everyone)
2. [Patient Guide](#2-patient-guide)
3. [Staff Guide](#3-staff-guide)
4. [Triage Officer Guide](#4-triage-officer-guide)
5. [Manager Guide](#5-manager-guide)
6. [Admin Guide](#6-admin-guide)
7. [Auditor Guide](#7-auditor-guide)
8. [Demo Accounts Reference](#8-demo-accounts-reference)

---

## 1. Getting Started — Everyone

### 1.1 Opening the Application

1. Make sure the backend and frontend are both running (see `README.md` for setup).
2. Open your browser and go to: **`http://localhost:5173`**
3. You will see the **Patient Voice landing page** with a glassmorphic dark design.

### 1.2 Registering a New Account

> ℹ️ Self-registration is available for **Patients only**. All staff accounts must be created by an Admin.

1. Click **"Login / Register"** in the top-right navbar.
2. On the Auth page, click the **"Register"** tab.
3. Fill in:
   - **Full Name** — your display name (min 1, max 120 characters)
   - **Email Address** — your unique login email
   - **Password** — minimum 6 characters
4. Click **"Create Account"**.
5. On success, you are redirected to the **Login** tab automatically.

### 1.3 Logging In

1. Click **"Login / Register"** in the navbar.
2. Enter your **email** and **password**.
3. Click **"Sign In"**.
4. The navbar will update to show your name and role, and you will be redirected based on your role.

### 1.4 Logging Out

- Click the **"Logout"** button (top-right corner, always visible when logged in).
- You are returned to the home page and your session is cleared.

### 1.5 Navigation Overview

| Role | Navbar Links Available |
|---|---|
| Patient | Dashboard · New Complaint · Logout |
| Staff | Inbox · Logout |
| Triage | Inbox · Logout |
| Manager | Inbox · Dashboard · Logout |
| Admin | Inbox · Dashboard · Logout |
| Auditor | Inbox · Logout |

---

## 2. Patient Guide

> **Login:** `john.doe@example.com` / `password123`

As a Patient, you are the primary user of the system. You can submit complaints, track their progress, communicate with staff, rate your experience, and reopen cases you feel were not resolved satisfactorily.

---

### 2.1 Viewing Your Patient Dashboard

1. After logging in, click **"Dashboard"** in the navbar (or you are redirected there automatically).
2. You will see three **KPI cards** at the top:
   - 🔵 **Total Cases** — all cases you have ever submitted
   - 🟣 **In Progress** — cases currently being worked on (SUBMITTED, ACKNOWLEDGED, IN_REVIEW, ACTION_REQUIRED, REOPENED)
   - 🟢 **Resolved** — cases in RESOLVED or CLOSED status
3. Below the cards, a **"My Cases"** list shows all your submissions with:
   - Case title
   - Submission date
   - Case ID number
   - Status badge (blue for active, purple for resolved/closed)
4. On the right, an **Alerts panel** reminds you about the Satisfaction Rating feature.
5. Click any case row to open its **Case Detail page**.

---

### 2.2 Submitting a New Complaint or Feedback

1. Click **"New Complaint"** in the navbar (or the **"New Case"** button on your dashboard).
2. Fill in the complaint form:

   | Field | Description | Required? |
   |---|---|---|
   | **Title** | Short summary (3–300 characters) | ✅ Yes |
   | **Description** | Full details of the complaint (10–5000 characters) | ✅ Yes |
   | **Category** | Type of issue (e.g., Billing Error, Safety Hazard) | Optional |
   | **Priority** | Low / Medium / High / Critical | Optional (default: Medium) |
   | **Severity** | Low / Medium / High / Critical | Optional (default: Medium) |
   | **Incident Date** | When did it happen? | Optional |
   | **Location** | Where in the hospital? | Optional |
   | **Contact Preference** | How should staff reach you? (In-App / Email / Phone) | Optional |

3. Click **"Submit Complaint"**.
4. You will be taken to the **Case Detail page** with a success banner.
5. Your case is now in **SUBMITTED** status and the triage team has been notified.

> 💡 **Tip:** The more detail you provide (category, location, incident date), the faster your case can be routed to the right team.

---

### 2.3 Tracking a Case (Anonymous Submission)

If you submitted a complaint **without logging in**, you received a unique **Tracking Token** (a long string like `a3f8c2d1-...`) on the success screen.

To check on it later:
1. Go to the homepage or navigate directly to: `http://localhost:5173/case/YOUR_TOKEN_HERE`
2. You will see the case's current status, description, and all public messages from staff.

> ⚠️ **Save your token!** There is no way to recover it if lost.

---

### 2.4 Viewing a Case's Details

Click any case from your Dashboard or navigate to `/case/<id>`. The Case Detail page shows:

- **Title and status badge** at the top
- **Escalation badge** (red "ESCALATED") if the case has been escalated
- **Full description** you originally submitted
- **SLA deadline** — when the hospital is expected to respond (colour-coded: green = on track, yellow = at risk, red = breached)
- **Resolution Summary** (green panel) — shown once staff resolve the case
- **Conversation thread** — all messages exchanged with staff

---

### 2.5 Messaging Staff on a Case

1. Open a case from your Dashboard.
2. Scroll down to the **"Conversation"** section.
3. Type your message in the text area.
4. Click **"Send"**.
5. Staff will see your message and can reply — you'll receive a notification when they do.

> 📝 **Note:** You can only see **public messages**. Internal staff notes are hidden from you.

---

### 2.6 Receiving Notifications

- When your case status changes to **RESOLVED**, **CLOSED**, or **ACTION_REQUIRED**, you receive an **in-app notification**.
- When a staff member replies to your case, you receive a notification.
- Notifications appear in your browser as in-app alerts (the system does not send real emails in this demo build).

---

### 2.7 Rating Your Experience (CSAT)

After your case is **officially CLOSED** by a Manager:

1. Open the case from your Dashboard.
2. A golden **"Rate Your Resolution"** widget will appear at the top of the case.
3. Hover over the **stars** (1–5) and click to select your rating:
   - ⭐ 1 = Very Dissatisfied
   - ⭐⭐⭐ 3 = Neutral
   - ⭐⭐⭐⭐⭐ 5 = Very Satisfied
4. Optionally type a **comment** about your experience.
5. Click **"Submit Rating"**.
6. A green "Thank you!" confirmation appears and your rating is permanently saved.

> ℹ️ You can only submit a rating **once** per case. The rating cannot be edited after submission.

---

### 2.8 Reopening a Case

If you feel your case was not properly resolved:

1. Open the case (it must be in **CLOSED** or **RESOLVED** status).
2. Click the **"Reopen Case"** button (purple outline).
3. The case status changes to **REOPENED** and staff are notified.
4. You can then add a message explaining why you are reopening.

---

## 3. Staff Guide

> **Login:** `staff.billing@hospital.com` or `staff.facilities@hospital.com` or `staff.clinical@hospital.com` / `password123`

Staff members handle cases assigned to their specific department. They can investigate, communicate with patients, and mark cases as resolved.

---

### 3.1 Viewing Your Inbox

1. After logging in, click **"Inbox"** in the navbar.
2. The Staff Inbox shows all cases in **your department** that are not yet closed.
3. Each case row shows:
   - Case ID and title
   - Status badge
   - Priority badge
   - Whether the case is escalated (red highlight)
   - SLA status (green/yellow/red)
4. Click any case row to open it.

---

### 3.2 Filtering and Searching Cases

In the Inbox, use the filter controls to find specific cases:
- **Search bar** — searches case titles and descriptions
- **Status dropdown** — filter by a specific status (e.g., IN_REVIEW only)
- **Priority filter** — show only Critical or High priority cases

---

### 3.3 Moving a Case Through the Workflow

When viewing a case, you see action buttons based on its current status:

| Current Status | Button Available | Result |
|---|---|---|
| SUBMITTED / ACKNOWLEDGED | "Mark In Review" | → IN_REVIEW |
| IN_REVIEW | "Resolve" | → RESOLVED |
| Any active status | "Escalate" | Flags as ESCALATED, notifies Manager |

1. Click the appropriate button for the action you want to take.
2. The status updates instantly and an audit event is recorded.
3. If the case moves to **RESOLVED**, you should add a **resolution message** in the conversation thread first to inform the patient.

---

### 3.4 Communicating with Patients

1. Open a case.
2. Scroll to the **Conversation** section.
3. Type your message in the text box.
4. **Important:** There is a checkbox labeled **"Internal Note (Hidden from Patient)"**:
   - Leave it **unchecked** for patient-visible messages.
   - Check it to write internal notes (shown with a pink border) visible only to staff.
5. Click **"Send"**.

---

### 3.5 Tracking SLA Compliance

Each case shows its SLA status next to the deadline:
- 🟢 **on_track** — plenty of time remaining
- 🟡 **at_risk** — less than 4 hours remaining
- 🔴 **breached** — deadline has passed
- ✅ **completed** — case was resolved/closed (SLA no longer applies)

---

## 4. Triage Officer Guide

> **Login:** `triage@hospital.com` / `password123`

Triage Officers are the first responders. They see **all incoming cases** across all departments and are responsible for routing and initial acknowledgement.

---

### 4.1 Viewing All Incoming Cases

1. Click **"Inbox"** in the navbar.
2. Unlike Staff, you see **all cases across all departments** (not filtered by department).
3. New SUBMITTED cases appear at the top (sorted by newest first).

---

### 4.2 Acknowledging and Routing a Case

1. Open a newly submitted case.
2. To acknowledge it, click **"Mark In Review"** — this moves it to IN_REVIEW and signals you are looking at it.
3. To route to a specific department, use the case PATCH to update `department_id` (done via the admin panel or by a Manager).

---

### 4.3 Rejecting a Case

If a case is invalid, a duplicate, or outside scope:
1. Open the case.
2. Click **"Mark In Review"** first if needed, then your interface will show a **Reject** option.
3. Rejected cases can be reopened by the patient if they disagree.

---

### 4.4 Escalating a Case

If you identify a case that requires urgent management attention:
1. Open the case.
2. Click the **"Escalate"** button (pink/red outline).
3. The case is flagged with an ESCALATED badge.
4. All Managers and Admins receive an immediate notification.

---

## 5. Manager Guide

> **Login:** `manager@hospital.com` / `password123`

Managers have the highest case-handling authority. They can close cases, view the full analytics dashboard, export data, and access the average patient satisfaction score.

---

### 5.1 Viewing the Analytics Dashboard

1. Click **"Dashboard"** in the navbar.
2. You see **five KPI cards**:
   - 📦 **Total Cases** — all cases ever submitted
   - 📊 **Open Cases** — all active/in-progress cases
   - ✅ **Resolved** — all resolved cases
   - 🔴 **SLA Breached** — cases that missed their deadline (card border turns red if > 0)
   - ⭐ **Avg CSAT / 5** — the average patient satisfaction score (gold, across all rated cases)
3. Below the cards, **Performance KPIs** show:
   - Average resolution time (in hours)
   - Average first response time (in hours)
   - SLA breach rate (percentage)
   - Patient satisfaction score (detailed)
4. A **"Cases by Department"** panel shows the breakdown of case volume per department.

---

### 5.2 Exporting the Case Report (CSV)

1. On the Dashboard, click the **"Export CSV"** button (top-right).
2. Your browser will automatically download a file called `patient_voice_cases.csv`.
3. The CSV contains one row per case with columns:
   - ID, Title, Status, Priority, Is Escalated
   - Patient ID, Assigned To ID
   - Department, Category
   - Created At, Resolved At, Closed At, SLA Due
   - CSAT Rating

> 💡 Open the CSV in Excel, Google Sheets, or any spreadsheet application for analysis.

---

### 5.3 Closing a Case

Only Managers (and Admins) can officially close a RESOLVED case:

1. Open a case that is in **RESOLVED** status.
2. You will see a **"Close Case"** button (purple outline).
3. The system requires a **Resolution Summary** before closing — either enter it in the update payload, or ensure one was provided when the case was resolved.
4. Click **"Close Case"**.
5. The status changes to **CLOSED**, `closed_at` is recorded, and the patient is notified.
6. The patient can now submit their CSAT rating.

---

### 5.4 Handling Escalated Cases

1. When a case is escalated, you receive an in-app notification.
2. In your Inbox, escalated cases are highlighted.
3. Review the case, communicate with the assigned staff member, and make decisions.
4. You can re-assign the case, close it, or modify its priority.

---

## 6. Admin Guide

> **Login:** `admin@hospital.com` / `password123`

Admins have full system access. In addition to everything a Manager can do, Admins can manage users, departments, and categories.

---

### 6.1 Managing Users

> Access via the Admin panel (if implemented as a separate page) or directly via the API at `http://localhost:8000/docs`.

**Creating a new staff user:**
1. Go to `http://localhost:8000/docs` (Swagger UI).
2. Log in using the **Authorize** button (paste your JWT token).
3. Use `POST /api/admin/users` with the payload:
   ```json
   {
     "name": "New Staff Member",
     "email": "staff.new@hospital.com",
     "password": "password123",
     "role": "Staff",
     "department_id": 1
   }
   ```
4. Valid roles: `Admin`, `Manager`, `Triage`, `Staff`, `Patient`, `Auditor`

**Updating a user:**
- Use `PATCH /api/admin/users/{id}` to change their role, department, or status.

**Suspending a user:**
- Use `PATCH /api/admin/users/{id}` with `{"status": "suspended"}`.
- Suspended users cannot log in.

---

### 6.2 Managing Departments

Departments determine which staff members see which cases.

**Creating a department:**
1. Use `POST /api/admin/departments`:
   ```json
   { "name": "Radiology", "description": "X-ray and imaging department" }
   ```

**Editing a department:**
- Use `PATCH /api/admin/departments/{id}`

---

### 6.3 Managing Categories & SLA Rules

Categories auto-route cases to departments and set SLA deadlines.

**Creating a category:**
1. Use `POST /api/admin/categories`:
   ```json
   {
     "name": "Radiology Complaint",
     "default_department_id": 6,
     "sla_hours": 48
   }
   ```

**SLA Calculation explained:**
- `sla_due_at = submission_time + (sla_hours × priority_multiplier)`
- Multipliers: Critical = 0.5×, High = 0.75×, Medium = 1.0×, Low = 1.5×
- Example: A **High priority** case in a **48-hour SLA** category → deadline in **36 hours**

---

### 6.4 Performing All Manager Actions

Admins can do everything Managers can:
- Close cases
- Export CSV reports
- View analytics
- Handle escalations

---

## 7. Auditor Guide

> **Login:** `auditor@hospital.com` / `password123`

Auditors have **read-only** access to the entire system. They can view all cases and the complete global audit trail for compliance purposes.

---

### 7.1 Viewing All Cases

1. Click **"Inbox"** in the navbar.
2. You see all cases across all departments (no editing controls are shown).
3. Use filters and search to find specific cases.

---

### 7.2 Viewing the Global Audit Log

The audit log records **every action ever taken** in the system — immutably.

1. Go to `http://localhost:8000/docs` (Swagger UI).
2. Authorize with your Auditor JWT token.
3. Use `GET /api/analytics/audit-log`.
4. Each entry shows:
   - **Case ID** the action was performed on
   - **User** who performed it (name and ID)
   - **Action** label (e.g., "Case Updated", "Satisfaction Rating Submitted")
   - **Old State → New State** for status transitions
   - **Details** — additional context
   - **Timestamp** (UTC)

---

### 7.3 Audit Actions Recorded

Every significant action generates an immutable audit event:

| Action Label | When It's Created |
|---|---|
| `Case Created` | Patient submits a new case |
| `Case Updated` | Any status change, priority change, reassignment |
| `Message Added` | Patient or staff sends a public message |
| `Internal Note Added` | Staff posts an internal-only note |
| `Case Escalated` | Any user escalates the case |
| `Satisfaction Rating Submitted` | Patient submits a CSAT rating |

---

## 8. Demo Accounts Reference

All accounts use the password: **`password123`**

| Role | Email | Can Do |
|---|---|---|
| **Admin** | `admin@hospital.com` | Everything |
| **Manager** | `manager@hospital.com` | Close cases, analytics, CSV export |
| **Triage** | `triage@hospital.com` | Route and triage all cases |
| **Staff (Billing)** | `staff.billing@hospital.com` | Handle Billing dept cases |
| **Staff (Facilities)** | `staff.facilities@hospital.com` | Handle Facilities dept cases |
| **Staff (Clinical)** | `staff.clinical@hospital.com` | Handle Clinical Care cases |
| **Auditor** | `auditor@hospital.com` | Read-only access + audit log |
| **Patient 1** | `john.doe@example.com` | Submit/track own cases |
| **Patient 2** | `jane.smith@example.com` | Submit/track own cases |
| **Patient 3** | `robert.j@example.com` | Submit/track own cases (has CLOSED case #6) |

---

## 9. Quick Feature Reference

### Case Status Lifecycle

```
[Patient submits] → SUBMITTED
   ↓ (Triage/Staff)
ACKNOWLEDGED → IN_REVIEW → ACTION_REQUIRED ⟷ IN_REVIEW
                         ↓ (Staff/Manager)
                      RESOLVED → CLOSED ← (Manager/Admin only)
                                    ↓ (Patient)
                                REOPENED
```

### Who Can Do What — Quick Chart

| Action | Patient | Staff | Triage | Manager | Admin | Auditor |
|---|---|---|---|---|---|---|
| Submit complaint | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| View own cases | ✅ | — | — | — | — | — |
| View dept cases | ❌ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Acknowledge/triage | ❌ | ✅ | ✅ | ✅ | ✅ | ❌ |
| Resolve a case | ❌ | ✅ | ❌ | ✅ | ✅ | ❌ |
| Close a case | ❌ | ❌ | ❌ | ✅ | ✅ | ❌ |
| Reopen a case | ✅ | ❌ | ❌ | ✅ | ✅ | ❌ |
| Escalate a case | ❌ | ❌ | ✅ | ✅ | ✅ | ❌ |
| Send message | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |
| Write internal note | ❌ | ✅ | ✅ | ✅ | ✅ | ❌ |
| Submit CSAT rating | ✅ (own closed) | ❌ | ❌ | ❌ | ❌ | ❌ |
| View analytics | ❌ | ❌ | ✅ | ✅ | ✅ | ✅ |
| Export CSV | ❌ | ❌ | ❌ | ✅ | ✅ | ❌ |
| Manage users | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| Manage departments | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| View audit log | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ |

---

*Patient Voice — Hospital Complaint & Feedback Management System*  
*Backend: FastAPI + SQLite | Frontend: React + Vite | Auth: JWT (HS256)*

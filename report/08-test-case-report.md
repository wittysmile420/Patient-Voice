# Test Case Report

This report contains test cases designed to verify the functional requirements of the Patient Voice system.

| Test ID | REQ ID | Title | Preconditions | Steps | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TC-01 | REQ-01 | Patient Registration (Pass) | None | 1. Navigate to /auth <br> 2. Select Register <br> 3. Enter valid name, email, password <br> 4. Submit | Account created, logged in, redirected to home. | As Expected | Pass |
| TC-02 | REQ-01 | Patient Registration (Fail - Dup) | Email 'john@test.com' exists | 1. Navigate to /auth <br> 2. Select Register <br> 3. Enter 'john@test.com' <br> 4. Submit | System displays "Email already registered" error. | As Expected | Pass |
| TC-03 | REQ-02 | Submit Case (Pass) | Logged in as Patient | 1. Navigate to /submit <br> 2. Fill required fields <br> 3. Submit | Case created, redirected to case detail view with ID. | As Expected | Pass |
| TC-04 | REQ-03 | Anonymous Submit (Pass) | Logged out | 1. Navigate to /submit <br> 2. Fill required fields <br> 3. Submit | Case created, unique tracking token displayed to user. | As Expected | Pass |
| TC-05 | REQ-04 | RBAC Check (Fail - Unauthorized) | Logged in as Patient | 1. Attempt to access `/inbox` or `/dashboard` | System denies access (UI hides link, API returns 403). | As Expected | Pass |
| TC-06 | REQ-05 | State Transition (Pass) | Logged in as Staff, Case is IN_REVIEW | 1. Open case <br> 2. Click "Resolve" | Status changes to RESOLVED. | As Expected | Pass |
| TC-07 | REQ-05 | Invalid Transition (Fail) | Logged in as Triage, Case is SUBMITTED | 1. Attempt to change status directly to CLOSED via API | API returns 400 Bad Request (Invalid Transition). | As Expected | Pass |
| TC-08 | REQ-10 | Send Message (Pass) | Logged in as Patient | 1. Open own case <br> 2. Type message <br> 3. Send | Message appears in timeline. | As Expected | Pass |
| TC-09 | REQ-11 | Internal Note (Pass) | Logged in as Staff | 1. Open case <br> 2. Type message <br> 3. Check "Internal Note" <br> 4. Send | Message appears highlighted for staff. Patient cannot see it. | As Expected | Pass |
| TC-10 | REQ-12 | SLA Calculation (Pass) | Category "Billing" has 48h SLA | 1. Create case with Critical Priority and Billing category | System calculates SLA as current time + 24h (Critical = 0.5x multiplier). | As Expected | Pass |
| TC-11 | REQ-16 | Close Requires Resolution (Fail) | Logged in as Manager | 1. Attempt to close an IN_REVIEW case without resolution summary | API returns 400 Bad Request. | As Expected | Pass |
| TC-12 | REQ-18 | Immutable Metadata (Fail) | Logged in as Patient | 1. Send PATCH request to change priority to "Critical" | API returns 403 Forbidden. | As Expected | Pass |
| TC-13 | REQ-22 | Dashboard Access (Pass) | Logged in as Manager | 1. Navigate to /dashboard | Dashboard loads with KPIs and charts. | As Expected | Pass |

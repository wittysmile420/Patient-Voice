# Traceability Matrix

This matrix maps functional requirements to their corresponding Use Cases and Test Cases to ensure complete coverage.

| Requirement ID | Requirement Summary | Use Case ID | Test Case ID |
| :--- | :--- | :--- | :--- |
| REQ-01 | Patient Registration | (Implied Auth) | TC-01, TC-02 |
| REQ-02 | Submit Complaint (Auth) | UC1 | TC-03 |
| REQ-03 | Anonymous Submission | UC1 | TC-04 |
| REQ-04 | Enforce RBAC | UC4, UC7, UC8, UC9 | TC-05 |
| REQ-05 | State Machine Workflow | UC4, UC6, UC7 | TC-06, TC-07 |
| REQ-06 | View Case Timeline | UC2 | TC-03 |
| REQ-07 | Triage Inbox | UC4 | - (Covered in E2E) |
| REQ-08 | Assign Case | UC4 | - (Covered in Unit) |
| REQ-09 | Department Staff View | UC4 | - (Covered in E2E) |
| REQ-10 | Two-way Messaging | UC3 | TC-08 |
| REQ-11 | Internal Notes | UC5 | TC-09 |
| REQ-12 | SLA Due Date Computation | UC1 | TC-10 |
| REQ-13 | SLA Visual Flags | UC4 | - (Covered in E2E) |
| REQ-14 | Manual Escalation | UC4 | - (Covered in Unit) |
| REQ-15 | Audit Log Generation | UC1, UC4, UC6 | - (Covered in Unit) |
| REQ-16 | Resolution Summary on Close | UC6, UC7 | TC-11 |
| REQ-17 | Patient Reopen Case | UC2 | - (Covered in Unit) |
| REQ-18 | Prevent Patient Modifying Meta | UC2 | TC-12 |
| REQ-19 | Admin: Manage Departments | UC9 | - (Covered in Integration) |
| REQ-20 | Admin: Manage Categories/SLA | UC9 | - (Covered in Integration) |
| REQ-21 | Admin: Manage Users | UC9 | - (Covered in Integration) |
| REQ-22 | Dashboard KPIs | UC8 | TC-13 |
| REQ-23 | Dashboard Charts | UC8 | TC-13 |
| REQ-24 | Avg Resolution Metric | UC8 | TC-13 |
| REQ-25 | Avg Response Metric | UC8 | TC-13 |
| REQ-26 | Staff Inbox Filtering | UC4 | - (Covered in E2E) |
| REQ-27 | Notification on Message | UC3 | - (Covered in Integration) |
| REQ-28 | Notification on Assign | UC4 | - (Covered in Integration) |

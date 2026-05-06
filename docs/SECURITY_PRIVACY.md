# Security and Privacy Guidelines

## Authentication & Authorization

* **JWT (JSON Web Tokens):** The system relies on stateless JWTs for secure authentication. Tokens contain the user's `email` and `role` in the payload. They are signed using a robust `SECRET_KEY` configured via environment variables.
* **RBAC (Role-Based Access Control):** Authorization is strictly enforced server-side. FastAPI dependencies intercept requests and validate that the `role` in the JWT matches the required roles for the endpoint (e.g., `require_role(["Admin"])`).
* **Password Security:** All passwords are mathematically hashed using `bcrypt` (via `passlib`) before being stored in the database. The system never stores plaintext passwords.

## Data Privacy & IDOR Prevention

* **Insecure Direct Object Reference (IDOR) Prevention:** Endpoints are guarded against unauthorized access to foreign cases. For instance, if a `Patient` requests `/api/cases/5`, the backend strictly validates that the `patient_id` on the case matches the authenticated user's ID. Staff are similarly restricted to their assigned departments where applicable.
* **Internal Notes:** Communications between staff regarding a case can be marked as `is_internal = True`. The API explicitly strips these messages from the payload when a patient queries their case messages, preventing sensitive internal deliberations from leaking.
* **Anonymous Tracking:** The system supports anonymous feedback submissions. These cases are decoupled from user identities and can only be tracked using a high-entropy UUID tracking token generated at submission.

## Compliance and Auditability

* **Immutable Audit Trail:** The `CaseEvent` table acts as an append-only log. Every state transition, metadata change, and reassignment creates a permanent record detailing the `user_id`, the `action`, the `old_state`, the `new_state`, and the `timestamp`.
* **Database Access:** Under no circumstances does the application logically delete an audit event.

## API Protection

* **Rate Limiting:** Public endpoints (like login, registration, and anonymous submission) are protected against brute-force and DDoS attacks using `slowapi`, which rate-limits requests based on IP addresses.
* **CORS:** Cross-Origin Resource Sharing is restricted to known, trusted frontend domains (configurable in `main.py`).

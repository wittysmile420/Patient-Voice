# API Reference — Patient Voice System

## Base URL
- **Development**: `http://localhost:8000`  
- **API Docs (Swagger UI)**: `http://localhost:8000/docs`  
- **OpenAPI Schema**: `http://localhost:8000/openapi.json`

## Authentication
All protected endpoints require a `Bearer` token in the `Authorization` header:
```
Authorization: Bearer <access_token>
```
Tokens are obtained from `POST /auth/login` and expire after **60 minutes**.

---

## Auth Endpoints `/auth`

| Method | Path | Auth Required | Roles | Description |
|---|---|---|---|---|
| POST | `/auth/register` | No | — | Register a new Patient account |
| POST | `/auth/login` | No | — | Login (OAuth2 form), returns JWT |
| GET | `/auth/me` | Yes | Any | Get the currently authenticated user's profile |

### `POST /auth/register`
**Request Body:**
```json
{ "name": "John Doe", "email": "john@example.com", "password": "password123" }
```
**Response `201`:**
```json
{ "id": 1, "name": "John Doe", "email": "john@example.com", "role": "Patient", "status": "active" }
```

### `POST /auth/login`
**Request Body:** `application/x-www-form-urlencoded`
```
username=john@example.com&password=password123
```
**Response `200`:**
```json
{ "access_token": "eyJ...", "token_type": "bearer" }
```

---

## Cases Endpoints `/cases`

| Method | Path | Auth Required | Roles | Description |
|---|---|---|---|---|
| POST | `/cases/` | Optional | Any | Submit a new case (anonymous if no token) |
| GET | `/cases/` | Yes | Any | List cases (RBAC-filtered) |
| GET | `/cases/track/{token}` | No | — | Track anonymous case by token |
| GET | `/cases/{id}` | Yes | Any | Get case detail (RBAC-checked) |
| PATCH | `/cases/{id}` | Yes | Any | Update case / perform status transition |
| POST | `/cases/{id}/messages` | Yes | Any | Add message/internal note |
| GET | `/cases/{id}/messages` | Yes | Any | Get conversation thread |
| GET | `/cases/{id}/events` | Yes | Staff+ | Get audit trail |
| POST | `/cases/{id}/satisfaction` | Yes | Patient | Submit CSAT rating (CLOSED cases only) |

### Query Parameters for `GET /cases/`
| Param | Type | Description |
|---|---|---|
| `status` | string | Filter by case status |
| `priority` | string | Filter by priority |
| `department_id` | int | Filter by department (Manager/Admin only) |
| `category_id` | int | Filter by category |
| `is_escalated` | bool | Filter escalated cases |
| `search` | string | Full-text search on title and description |
| `sla_risk` | string | `breached` or `at_risk` |
| `page` | int | Page number (default 1) |
| `per_page` | int | Items per page (default 20, max 100) |

### `PATCH /cases/{id}` — State Transition Table
| From Status | To Status | Allowed Roles |
|---|---|---|
| SUBMITTED | ACKNOWLEDGED | Triage, Staff, Manager, Admin |
| SUBMITTED | IN_REVIEW | Triage, Staff, Manager, Admin |
| SUBMITTED | REJECTED | Triage, Manager, Admin |
| ACKNOWLEDGED | IN_REVIEW | Triage, Staff, Manager, Admin |
| IN_REVIEW | ACTION_REQUIRED | Triage, Staff, Manager, Admin |
| IN_REVIEW | RESOLVED | Staff, Manager, Admin |
| IN_REVIEW | REJECTED | Triage, Manager, Admin |
| RESOLVED | CLOSED | Manager, Admin (requires `resolution_summary`) |
| RESOLVED | REOPENED | Patient, Manager, Admin |
| CLOSED | REOPENED | Patient, Manager, Admin |
| REJECTED | REOPENED | Patient, Manager, Admin |
| REOPENED | IN_REVIEW | Triage, Staff, Manager, Admin |

### `POST /cases/{id}/satisfaction` — Business Rules
- Only the **Patient who owns the case** can submit
- Case must be in status **`CLOSED`**
- Can only be submitted **once** (returns 400 if already rated)

---

## Analytics Endpoints `/analytics`

| Method | Path | Auth Required | Roles | Description |
|---|---|---|---|---|
| GET | `/analytics/dashboard` | Yes | Admin, Manager, Triage | Full analytics dashboard |
| GET | `/analytics/metrics` | Yes | Admin, Manager, Triage | Lightweight summary only |
| GET | `/analytics/audit-log` | Yes | Admin, Auditor | Global audit log with pagination |
| GET | `/analytics/export` | Yes | Admin, Manager | Download all cases as CSV |

### `GET /analytics/dashboard` Response Structure
```json
{
  "summary": {
    "total_cases": 42,
    "open_cases": 15,
    "closed_cases": 10,
    "resolved_cases": 12,
    "escalated_cases": 3,
    "sla_breached_cases": 2,
    "average_resolution_hours": 36.5,
    "average_first_response_hours": 2.3,
    "sla_breach_rate": 4.8,
    "average_satisfaction_score": 4.2
  },
  "cases_by_category": [{ "category_name": "Billing Error", "count": 12 }],
  "cases_by_department": [{ "department_name": "Billing", "count": 18 }],
  "cases_over_time": [{ "date": "2026-05-01", "count": 3 }],
  "status_distribution": { "SUBMITTED": 5, "IN_REVIEW": 10, "CLOSED": 10 }
}
```

---

## Users Endpoints `/users`

| Method | Path | Auth Required | Roles | Description |
|---|---|---|---|---|
| GET | `/users/` | Yes | Admin, Manager | List all system users |
| POST | `/users/` | Yes | Admin | Create any role user |
| PATCH | `/users/{id}` | Yes | Admin | Update user role/dept/status |
| DELETE | `/users/{id}` | Yes | Admin | Soft-delete (set status=inactive) |

---

## Departments Endpoints `/departments`

| Method | Path | Auth Required | Roles | Description |
|---|---|---|---|---|
| GET | `/departments/` | Yes | Any | List departments |
| POST | `/departments/` | Yes | Admin | Create department |
| PATCH | `/departments/{id}` | Yes | Admin | Update department |
| DELETE | `/departments/{id}` | Yes | Admin | Delete department |

---

## Categories Endpoints `/categories`

| Method | Path | Auth Required | Roles | Description |
|---|---|---|---|---|
| GET | `/categories/` | Yes | Any | List categories with SLA hours |
| POST | `/categories/` | Yes | Admin | Create category |
| PATCH | `/categories/{id}` | Yes | Admin | Update SLA or default department |
| DELETE | `/categories/{id}` | Yes | Admin | Delete category |

---

## Notifications Endpoints `/notifications`

| Method | Path | Auth Required | Roles | Description |
|---|---|---|---|---|
| GET | `/notifications/` | Yes | Any | Get current user's notifications |
| POST | `/notifications/{id}/read` | Yes | Any | Mark notification as read |
| POST | `/notifications/read-all` | Yes | Any | Mark all as read |

---

## Standard Error Responses

| Status Code | Meaning | Common Cause |
|---|---|---|
| 400 | Bad Request | Invalid state transition, missing resolution summary |
| 401 | Unauthorized | Missing or expired JWT token |
| 403 | Forbidden | Insufficient role or wrong resource owner |
| 404 | Not Found | Case/user/department ID does not exist |
| 422 | Unprocessable Entity | DTO validation failure (wrong type, out of range) |
| 429 | Too Many Requests | Rate limit exceeded on auth endpoints |

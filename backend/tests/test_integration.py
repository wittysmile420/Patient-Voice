"""
Integration Tests: full endpoint flows for core operations.
"""

import pytest


class TestAuthFlow:
    """Integration tests for authentication."""

    def test_login_success(self, client):
        resp = client.post("/api/auth/login", data={"username": "admin@test.com", "password": "password123"})
        assert resp.status_code == 200
        assert "access_token" in resp.json()

    def test_login_wrong_password(self, client):
        resp = client.post("/api/auth/login", data={"username": "admin@test.com", "password": "wrong"})
        assert resp.status_code == 401

    def test_login_nonexistent_user(self, client):
        resp = client.post("/api/auth/login", data={"username": "nobody@test.com", "password": "password123"})
        assert resp.status_code == 401

    def test_register_patient(self, client):
        resp = client.post("/api/auth/register", json={"name": "New Patient", "email": "new@test.com", "password": "password123"})
        assert resp.status_code == 201
        assert resp.json()["role"] == "Patient"

    def test_register_duplicate_email(self, client):
        resp = client.post("/api/auth/register", json={"name": "Dup", "email": "patient@test.com", "password": "password123"})
        assert resp.status_code == 400

    def test_me_endpoint(self, client):
        from tests.conftest import get_token, auth_header
        token = get_token(client, "patient@test.com")
        resp = client.get("/api/auth/me", headers=auth_header(token))
        assert resp.status_code == 200
        assert resp.json()["email"] == "patient@test.com"


class TestCaseWorkflow:
    """Integration tests for the complete case lifecycle."""

    def test_full_lifecycle(self, client):
        """Test: Submit → Acknowledge → In Review → Resolve → Close."""
        from tests.conftest import get_token, auth_header

        # Patient submits
        patient_token = get_token(client, "patient@test.com")
        resp = client.post(
            "/api/cases/",
            json={"title": "Full Lifecycle Test", "description": "Testing complete workflow from submit to close", "priority": "High", "category_id": 1},
            headers=auth_header(patient_token),
        )
        assert resp.status_code == 201
        case_id = resp.json()["id"]
        assert resp.json()["status"] == "SUBMITTED"
        assert resp.json()["sla_due_at"] is not None

        # Triage acknowledges
        triage_token = get_token(client, "triage@test.com")
        resp = client.patch(f"/api/cases/{case_id}", json={"status": "ACKNOWLEDGED"}, headers=auth_header(triage_token))
        assert resp.json()["status"] == "ACKNOWLEDGED"

        # Triage moves to review and assigns
        resp = client.patch(
            f"/api/cases/{case_id}",
            json={"status": "IN_REVIEW", "assigned_to_id": 4, "department_id": 1},
            headers=auth_header(triage_token),
        )
        assert resp.json()["status"] == "IN_REVIEW"

        # Staff adds a message
        staff_token = get_token(client, "staff@test.com")
        resp = client.post(
            f"/api/cases/{case_id}/messages",
            json={"message": "We are investigating your issue.", "is_internal": False},
            headers=auth_header(staff_token),
        )
        assert resp.status_code == 200

        # Staff resolves
        resp = client.patch(
            f"/api/cases/{case_id}",
            json={"status": "RESOLVED", "resolution_summary": "Issue has been resolved."},
            headers=auth_header(staff_token),
        )
        assert resp.json()["status"] == "RESOLVED"

        # Manager closes
        manager_token = get_token(client, "manager@test.com")
        resp = client.patch(
            f"/api/cases/{case_id}",
            json={"status": "CLOSED", "closure_note": "Verified resolution with patient."},
            headers=auth_header(manager_token),
        )
        assert resp.json()["status"] == "CLOSED"

        # Verify audit trail
        resp = client.get(f"/api/cases/{case_id}/events", headers=auth_header(manager_token))
        assert resp.status_code == 200
        assert len(resp.json()) >= 4  # Created, Acknowledged, In Review, Resolved, Closed

    def test_case_escalation(self, client):
        from tests.conftest import get_token, auth_header
        patient_token = get_token(client, "patient@test.com")
        resp = client.post(
            "/api/cases/",
            json={"title": "Escalation Test", "description": "Testing case escalation workflow", "priority": "Critical"},
            headers=auth_header(patient_token),
        )
        case_id = resp.json()["id"]

        manager_token = get_token(client, "manager@test.com")
        resp = client.patch(
            f"/api/cases/{case_id}",
            json={"is_escalated": True, "status": "IN_REVIEW"},
            headers=auth_header(manager_token),
        )
        assert resp.status_code == 200
        assert resp.json()["is_escalated"] is True

    def test_case_list_pagination(self, client):
        from tests.conftest import get_token, auth_header
        patient_token = get_token(client, "patient@test.com")
        # Create 3 cases
        for i in range(3):
            client.post(
                "/api/cases/",
                json={"title": f"Case {i}", "description": f"Pagination test case number {i}"},
                headers=auth_header(patient_token),
            )
        resp = client.get("/api/cases/?per_page=2&page=1", headers=auth_header(patient_token))
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 3
        assert len(data["cases"]) == 2
        assert data["page"] == 1


class TestAdminEndpoints:
    """Integration tests for admin CRUD."""

    def test_create_department(self, client):
        from tests.conftest import get_token, auth_header
        admin_token = get_token(client, "admin@test.com")
        resp = client.post(
            "/api/admin/departments",
            json={"name": "Radiology", "description": "Radiology department"},
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 201
        assert resp.json()["name"] == "Radiology"

    def test_create_category(self, client):
        from tests.conftest import get_token, auth_header
        admin_token = get_token(client, "admin@test.com")
        resp = client.post(
            "/api/admin/categories",
            json={"name": "X-Ray Issues", "sla_hours": 36, "default_department_id": 1},
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 201
        assert resp.json()["sla_hours"] == 36

    def test_update_category_sla(self, client):
        from tests.conftest import get_token, auth_header
        admin_token = get_token(client, "admin@test.com")
        resp = client.patch(
            "/api/admin/categories/1",
            json={"sla_hours": 24},
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 200
        assert resp.json()["sla_hours"] == 24

    def test_list_users(self, client):
        from tests.conftest import get_token, auth_header
        admin_token = get_token(client, "admin@test.com")
        resp = client.get("/api/admin/users", headers=auth_header(admin_token))
        assert resp.status_code == 200
        assert len(resp.json()) >= 5


class TestAnalytics:
    """Integration tests for analytics."""

    def test_dashboard_accessible_by_manager(self, client):
        from tests.conftest import get_token, auth_header
        token = get_token(client, "manager@test.com")
        resp = client.get("/api/analytics/dashboard", headers=auth_header(token))
        assert resp.status_code == 200
        data = resp.json()
        assert "summary" in data
        assert "cases_by_category" in data
        assert "cases_over_time" in data

    def test_metrics_endpoint(self, client):
        from tests.conftest import get_token, auth_header
        token = get_token(client, "triage@test.com")
        resp = client.get("/api/analytics/metrics", headers=auth_header(token))
        assert resp.status_code == 200

    def test_audit_log_admin_only(self, client):
        from tests.conftest import get_token, auth_header
        admin_token = get_token(client, "admin@test.com")
        resp = client.get("/api/analytics/audit-log", headers=auth_header(admin_token))
        assert resp.status_code == 200

        staff_token = get_token(client, "staff@test.com")
        resp = client.get("/api/analytics/audit-log", headers=auth_header(staff_token))
        assert resp.status_code == 403


class TestNotifications:
    """Integration tests for notifications."""

    def test_get_notifications(self, client):
        from tests.conftest import get_token, auth_header
        token = get_token(client, "patient@test.com")
        resp = client.get("/api/notifications/", headers=auth_header(token))
        assert resp.status_code == 200

    def test_unread_count(self, client):
        from tests.conftest import get_token, auth_header
        token = get_token(client, "patient@test.com")
        resp = client.get("/api/notifications/unread-count", headers=auth_header(token))
        assert resp.status_code == 200
        assert "count" in resp.json()

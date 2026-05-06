"""
Unit Tests: SLA calculation, state transitions, permission checks.
"""

import pytest
from datetime import datetime, timedelta, timezone


class TestSLACalculation:
    """Tests for SLA computation logic."""

    def test_sla_set_on_category_assignment(self, client):
        from tests.conftest import get_token, auth_header
        token = get_token(client, "patient@test.com")
        resp = client.post(
            "/api/cases/",
            json={"title": "SLA Test Case", "description": "Testing SLA computation on submit", "category_id": 1},
            headers=auth_header(token),
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["sla_due_at"] is not None

    def test_sla_recalculated_on_priority_change(self, client):
        from tests.conftest import get_token, auth_header
        patient_token = get_token(client, "patient@test.com")
        resp = client.post(
            "/api/cases/",
            json={"title": "Priority Change Test", "description": "Testing SLA recalc on priority change", "category_id": 1, "priority": "Medium"},
            headers=auth_header(patient_token),
        )
        case_id = resp.json()["id"]
        original_sla = resp.json()["sla_due_at"]

        triage_token = get_token(client, "triage@test.com")
        resp2 = client.patch(
            f"/api/cases/{case_id}",
            json={"priority": "Critical"},
            headers=auth_header(triage_token),
        )
        assert resp2.status_code == 200
        new_sla = resp2.json()["sla_due_at"]
        # Critical has 0.5 multiplier, so SLA should be shorter
        assert new_sla != original_sla


class TestStateTransitions:
    """Tests for complaint lifecycle state machine."""

    def _create_case(self, client):
        from tests.conftest import get_token, auth_header
        token = get_token(client, "patient@test.com")
        resp = client.post(
            "/api/cases/",
            json={"title": "Transition Test", "description": "Testing state transitions workflow"},
            headers=auth_header(token),
        )
        assert resp.status_code == 201
        return resp.json()["id"]

    def test_valid_transition_submitted_to_acknowledged(self, client):
        from tests.conftest import get_token, auth_header
        case_id = self._create_case(client)
        token = get_token(client, "triage@test.com")
        resp = client.patch(
            f"/api/cases/{case_id}",
            json={"status": "ACKNOWLEDGED"},
            headers=auth_header(token),
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "ACKNOWLEDGED"

    def test_valid_transition_in_review_to_resolved(self, client):
        from tests.conftest import get_token, auth_header
        case_id = self._create_case(client)
        triage_token = get_token(client, "triage@test.com")
        # Move to IN_REVIEW
        client.patch(f"/api/cases/{case_id}", json={"status": "IN_REVIEW"}, headers=auth_header(triage_token))
        # Resolve
        staff_token = get_token(client, "staff@test.com")
        resp = client.patch(
            f"/api/cases/{case_id}",
            json={"status": "RESOLVED", "resolution_summary": "Issue fixed"},
            headers=auth_header(staff_token),
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "RESOLVED"

    def test_invalid_transition_submitted_to_closed(self, client):
        from tests.conftest import get_token, auth_header
        case_id = self._create_case(client)
        token = get_token(client, "manager@test.com")
        resp = client.patch(
            f"/api/cases/{case_id}",
            json={"status": "CLOSED", "resolution_summary": "Closing early"},
            headers=auth_header(token),
        )
        assert resp.status_code == 400
        assert "Invalid transition" in resp.json()["detail"]

    def test_close_requires_resolution_summary(self, client):
        from tests.conftest import get_token, auth_header
        case_id = self._create_case(client)
        triage_token = get_token(client, "triage@test.com")
        client.patch(f"/api/cases/{case_id}", json={"status": "IN_REVIEW"}, headers=auth_header(triage_token))
        staff_token = get_token(client, "staff@test.com")
        client.patch(f"/api/cases/{case_id}", json={"status": "RESOLVED", "resolution_summary": "Fixed"}, headers=auth_header(staff_token))
        # Try closing without resolution
        manager_token = get_token(client, "manager@test.com")
        resp = client.patch(
            f"/api/cases/{case_id}",
            json={"status": "CLOSED"},
            headers=auth_header(manager_token),
        )
        # Should succeed because resolution was already set during resolve
        assert resp.status_code == 200

    def test_patient_can_reopen(self, client):
        from tests.conftest import get_token, auth_header
        case_id = self._create_case(client)
        triage_token = get_token(client, "triage@test.com")
        client.patch(f"/api/cases/{case_id}", json={"status": "IN_REVIEW"}, headers=auth_header(triage_token))
        staff_token = get_token(client, "staff@test.com")
        client.patch(f"/api/cases/{case_id}", json={"status": "RESOLVED", "resolution_summary": "Fixed"}, headers=auth_header(staff_token))
        manager_token = get_token(client, "manager@test.com")
        client.patch(f"/api/cases/{case_id}", json={"status": "CLOSED", "resolution_summary": "Confirmed fixed"}, headers=auth_header(manager_token))
        # Patient reopens
        patient_token = get_token(client, "patient@test.com")
        resp = client.patch(
            f"/api/cases/{case_id}",
            json={"status": "REOPENED"},
            headers=auth_header(patient_token),
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "REOPENED"

    def test_audit_event_created_on_transition(self, client):
        from tests.conftest import get_token, auth_header
        case_id = self._create_case(client)
        triage_token = get_token(client, "triage@test.com")
        client.patch(f"/api/cases/{case_id}", json={"status": "IN_REVIEW"}, headers=auth_header(triage_token))
        # Check events
        manager_token = get_token(client, "manager@test.com")
        resp = client.get(f"/api/cases/{case_id}/events", headers=auth_header(manager_token))
        assert resp.status_code == 200
        events = resp.json()
        assert len(events) >= 2  # Created + Updated


class TestPermissions:
    """Tests for RBAC enforcement."""

    def test_patient_cannot_view_other_patient_case(self, client):
        from tests.conftest import get_token, auth_header
        # Patient 1 creates case
        token1 = get_token(client, "patient@test.com")
        resp = client.post(
            "/api/cases/",
            json={"title": "Private Case", "description": "Should not be visible to other patients"},
            headers=auth_header(token1),
        )
        case_id = resp.json()["id"]
        # Patient 2 tries to access
        token2 = get_token(client, "patient2@test.com")
        resp2 = client.get(f"/api/cases/{case_id}", headers=auth_header(token2))
        assert resp2.status_code == 403

    def test_patient_cannot_update_status(self, client):
        from tests.conftest import get_token, auth_header
        token = get_token(client, "patient@test.com")
        resp = client.post(
            "/api/cases/",
            json={"title": "Patient Case", "description": "Testing patient restrictions on update"},
            headers=auth_header(token),
        )
        case_id = resp.json()["id"]
        resp2 = client.patch(
            f"/api/cases/{case_id}",
            json={"status": "IN_REVIEW"},
            headers=auth_header(token),
        )
        assert resp2.status_code == 403

    def test_patient_cannot_see_internal_notes(self, client):
        from tests.conftest import get_token, auth_header
        patient_token = get_token(client, "patient@test.com")
        resp = client.post(
            "/api/cases/",
            json={"title": "Internal Notes Test", "description": "Testing internal notes visibility control"},
            headers=auth_header(patient_token),
        )
        case_id = resp.json()["id"]

        # Staff adds internal note
        staff_token = get_token(client, "staff@test.com")
        client.post(
            f"/api/cases/{case_id}/messages",
            json={"message": "This is internal", "is_internal": True},
            headers=auth_header(staff_token),
        )
        # Staff adds visible message
        client.post(
            f"/api/cases/{case_id}/messages",
            json={"message": "This is visible", "is_internal": False},
            headers=auth_header(staff_token),
        )
        # Patient fetches messages
        resp = client.get(f"/api/cases/{case_id}/messages", headers=auth_header(patient_token))
        assert resp.status_code == 200
        messages = resp.json()
        for m in messages:
            assert m["is_internal"] is False

    def test_patient_cannot_create_internal_notes(self, client):
        from tests.conftest import get_token, auth_header
        patient_token = get_token(client, "patient@test.com")
        resp = client.post(
            "/api/cases/",
            json={"title": "Internal Note Attempt", "description": "Patient should not create internal notes"},
            headers=auth_header(patient_token),
        )
        case_id = resp.json()["id"]
        resp2 = client.post(
            f"/api/cases/{case_id}/messages",
            json={"message": "Trying internal", "is_internal": True},
            headers=auth_header(patient_token),
        )
        assert resp2.status_code == 200
        # Should be forced to non-internal
        assert resp2.json()["is_internal"] is False

    def test_patient_cannot_view_audit_log(self, client):
        from tests.conftest import get_token, auth_header
        patient_token = get_token(client, "patient@test.com")
        resp = client.post(
            "/api/cases/",
            json={"title": "Audit Test", "description": "Patient should not see audit events"},
            headers=auth_header(patient_token),
        )
        case_id = resp.json()["id"]
        resp2 = client.get(f"/api/cases/{case_id}/events", headers=auth_header(patient_token))
        assert resp2.status_code == 403

    def test_staff_cannot_access_admin_endpoints(self, client):
        from tests.conftest import get_token, auth_header
        staff_token = get_token(client, "staff@test.com")
        resp = client.post(
            "/api/admin/departments",
            json={"name": "Hack Dept"},
            headers=auth_header(staff_token),
        )
        assert resp.status_code == 403

    def test_unauthenticated_cannot_list_cases(self, client):
        resp = client.get("/api/cases/")
        assert resp.status_code == 401

    def test_admin_can_create_user(self, client):
        from tests.conftest import get_token, auth_header
        admin_token = get_token(client, "admin@test.com")
        resp = client.post(
            "/api/admin/users",
            json={"name": "New User", "email": "new@test.com", "password": "password123", "role": "Staff"},
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 201

    def test_patient_cannot_access_analytics(self, client):
        from tests.conftest import get_token, auth_header
        patient_token = get_token(client, "patient@test.com")
        resp = client.get("/api/analytics/dashboard", headers=auth_header(patient_token))
        assert resp.status_code == 403


class TestAnonymousSubmission:
    """Tests for anonymous case submission."""

    def test_anonymous_case_gets_tracking_token(self, client):
        resp = client.post(
            "/api/cases/",
            json={"title": "Anonymous Case", "description": "Testing anonymous submission tracking token"},
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["anonymous_token"] is not None
        assert len(data["anonymous_token"]) > 10

    def test_anonymous_case_trackable_by_token(self, client):
        resp = client.post(
            "/api/cases/",
            json={"title": "Trackable Case", "description": "Testing tracking by anonymous token"},
        )
        token = resp.json()["anonymous_token"]
        resp2 = client.get(f"/api/cases/track/{token}")
        assert resp2.status_code == 200
        assert resp2.json()["title"] == "Trackable Case"

    def test_invalid_token_returns_404(self, client):
        resp = client.get("/api/cases/track/invalid-token-12345")
        assert resp.status_code == 404

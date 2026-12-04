from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_clean_loan_matches_on_every_field():
    loan = client.get("/api/onboarding/loans/LN-1001").json()
    assert all(row["match"] for row in loan["fields"])


def test_ocr_misreads_are_flagged():
    loan = client.get("/api/onboarding/loans/LN-1002").json()
    mismatched = [row["field"] for row in loan["fields"] if not row["match"]]
    assert mismatched == ["borrower_name", "interest_rate"]


def test_missing_value_is_a_mismatch():
    loan = client.get("/api/onboarding/loans/LN-1003").json()
    closing = next(row for row in loan["fields"] if row["field"] == "closing_date")
    assert closing["match"] is False


def test_statuses():
    statuses = {loan["loan_id"]: loan["status"] for loan in client.get("/api/onboarding/loans").json()}
    assert statuses["LN-1001"] == "Reviewed"
    assert statuses["LN-1002"] == "Issues Found"
    assert statuses["LN-1006"] == "No Issues Found"


def test_loan_with_issues_cannot_be_reviewed():
    assert client.post("/api/onboarding/loans/LN-1005/review").status_code == 400


def test_reviewed_loan_shows_up_in_change_reporting():
    assert client.post("/api/onboarding/loans/LN-1006/review").status_code == 200
    assert client.get("/api/onboarding/loans/LN-1006").json()["status"] == "Reviewed"
    loan_ids = [loan["loan_id"] for loan in client.get("/api/changes/loans").json()]
    assert "LN-1006" in loan_ids


def test_approve_change_with_reason():
    response = client.post("/api/changes/2/approve", json={"reason": "Interest rate adjusted as expected"})
    assert response.status_code == 200
    assert response.json()["status"] == "Approved"
    assert response.json()["reason"] == "Interest rate adjusted as expected"


def test_approve_needs_a_known_reason():
    response = client.post("/api/changes/5/approve", json={"reason": "Looks fine"})
    assert response.status_code == 400


def test_flag_change_for_further_review():
    response = client.post("/api/changes/4/flag")
    assert response.status_code == 200
    assert response.json()["status"] == "Flagged"


def test_flagged_change_can_still_be_approved():
    response = client.post("/api/changes/3/approve", json={"reason": "Interest rate adjusted as expected"})
    assert response.json()["status"] == "Approved"


def test_approved_change_is_final():
    assert client.post("/api/changes/1/flag").status_code == 400
    assert client.post("/api/changes/1/approve", json={"reason": "Updated user properties"}).status_code == 400

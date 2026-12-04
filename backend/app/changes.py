"""
App 2: Change Reporting

Reports every change made to an onboarded loan (who, what, when, old -> new).
Changes come from other systems; nobody edits loans here. A reviewer either
approves each change (with a reason) or flags it for further review.

Change statuses: "Pending Review" -> "Approved" or "Flagged"
A flagged change can still be approved later. An approved change is final.
"""

from datetime import datetime

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app import mock_data as db

router = APIRouter(prefix="/api/changes", tags=["Change Reporting"])

# The reasons a reviewer can pick when approving a change.
APPROVAL_REASONS = [
    "Updated user properties",
    "Loan amount decreased as expected",
    "Interest rate adjusted as expected",
]

REVIEWER = "demo.user"  # No logins in the proof of concept.


class ApproveRequest(BaseModel):
    reason: str


def find_change(change_id):
    for change in db.CHANGE_LOG:
        if change["id"] == change_id:
            return change
    raise HTTPException(status_code=404, detail=f"Change {change_id} not found")


def mark_reviewed(change, status, reason=None):
    change["status"] = status
    change["reason"] = reason
    change["reviewed_by"] = REVIEWER
    change["reviewed_at"] = datetime.now().isoformat(timespec="seconds")
    return change


@router.get("/reasons")
def list_reasons():
    """The approval reasons shown in the Approve popup."""
    return APPROVAL_REASONS


@router.get("/loans")
def list_onboarded_loans():
    """Onboarded loans with how many changes each has, and how many still need review."""
    result = []
    for loan_id, loan in sorted(db.ONBOARDED_LOANS.items()):
        changes = [c for c in db.CHANGE_LOG if c["loan_id"] == loan_id]
        result.append({
            "loan_id": loan_id,
            "borrower_name": loan["borrower_name"],
            "change_count": len(changes),
            "open_count": sum(1 for c in changes if c["status"] != "Approved"),
        })
    return result


@router.get("")
def list_changes(loan_id: str | None = None):
    """The change report, newest first. Optionally filtered to one loan."""
    changes = [c for c in db.CHANGE_LOG if loan_id is None or c["loan_id"] == loan_id]
    return sorted(changes, key=lambda c: c["changed_at"], reverse=True)


@router.post("/{change_id}/approve")
def approve_change(change_id: int, request: ApproveRequest):
    change = find_change(change_id)
    if change["status"] == "Approved":
        raise HTTPException(status_code=400, detail="This change is already approved")
    if request.reason not in APPROVAL_REASONS:
        raise HTTPException(status_code=400, detail=f"Unknown reason '{request.reason}'")
    return mark_reviewed(change, "Approved", request.reason)


@router.post("/{change_id}/flag")
def flag_change(change_id: int):
    change = find_change(change_id)
    if change["status"] != "Pending Review":
        raise HTTPException(status_code=400, detail=f"Only pending changes can be flagged (this one is {change['status']})")
    return mark_reviewed(change, "Flagged")

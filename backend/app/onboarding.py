"""
App 1: Loan Onboarding

Compares each loan across the three sources (mortgage app, OCR document,
ODS database) field by field, and lets a reviewer mark clean loans as reviewed.
"""

from fastapi import APIRouter, HTTPException

from app import mock_data as db

router = APIRouter(prefix="/api/onboarding", tags=["Loan Onboarding"])

# The three sources, by the name the frontend uses.
SOURCES = {
    "mortgage_app": db.MORTGAGE_APP,
    "ocr_document": db.OCR_DOCUMENT,
    "ods_database": db.ODS_DATABASE,
}


def normalize(value):
    """Make values comparable: ignore case and extra spaces; 350000 == 350000.0."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    return " ".join(str(value).split()).lower()


def compare_loan(loan_id):
    """Return one row per field with each source's value and whether they all match."""
    rows = []
    for field in db.FIELDS:
        values = {name: source.get(loan_id, {}).get(field) for name, source in SOURCES.items()}
        distinct = {normalize(v) for v in values.values()}
        rows.append({
            "field": field,
            "values": values,
            # Match only if every source has a value and they're all the same.
            "match": len(distinct) == 1 and None not in distinct,
        })
    return rows


def loan_status(loan_id, rows):
    """One of: "Reviewed", "No Issues Found", "Issues Found"."""
    if loan_id in db.ONBOARDED_LOANS:
        return "Reviewed"
    if all(row["match"] for row in rows):
        return "No Issues Found"
    return "Issues Found"


def all_loan_ids():
    ids = set()
    for source in SOURCES.values():
        ids.update(source.keys())
    return sorted(ids)


@router.get("/loans")
def list_loans():
    """Summary list for the onboarding queue."""
    result = []
    for loan_id in all_loan_ids():
        rows = compare_loan(loan_id)
        result.append({
            "loan_id": loan_id,
            "borrower_name": db.MORTGAGE_APP.get(loan_id, {}).get("borrower_name"),
            "issues": sum(1 for row in rows if not row["match"]),
            "status": loan_status(loan_id, rows),
        })
    return result


@router.get("/loans/{loan_id}")
def get_loan(loan_id: str):
    """Field-by-field comparison for one loan."""
    if loan_id not in all_loan_ids():
        raise HTTPException(status_code=404, detail=f"Loan {loan_id} not found")
    rows = compare_loan(loan_id)
    return {"loan_id": loan_id, "status": loan_status(loan_id, rows), "fields": rows}


@router.post("/loans/{loan_id}/review")
def review_loan(loan_id: str):
    """Mark a loan as reviewed. Only allowed when no issues were found.

    The ODS record becomes the loan's starting point in the Change Reporting app.
    """
    if loan_id not in db.ODS_DATABASE:
        raise HTTPException(status_code=404, detail=f"Loan {loan_id} not found in ODS")
    status = loan_status(loan_id, compare_loan(loan_id))
    if status == "Reviewed":
        raise HTTPException(status_code=400, detail=f"Loan {loan_id} is already reviewed")
    if status == "Issues Found":
        raise HTTPException(status_code=400, detail=f"Loan {loan_id} has issues and can't be marked reviewed")
    db.ONBOARDED_LOANS[loan_id] = dict(db.ODS_DATABASE[loan_id])
    return {"loan_id": loan_id, "status": "Reviewed"}

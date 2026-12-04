"""
Fake data for the proof of concept. Nothing here is real.

Each "source" is a plain Python dict keyed by loan number. In a real system:
  MORTGAGE_APP -> API call to the loan origination system
  OCR_DOCUMENT -> output of an OCR service reading the signed loan documents
  ODS_DATABASE -> SQL query against the Operational Data Store

All data lives in memory, so it resets every time the server restarts.
"""

# The fields compared across all three sources (in display order).
FIELDS = [
    "borrower_name",
    "loan_amount",
    "interest_rate",
    "term_months",
    "property_address",
    "loan_type",
    "closing_date",
]


# ---------------------------------------------------------------------------
# Source 1: Mortgage application (what the borrower applied for)
# ---------------------------------------------------------------------------
MORTGAGE_APP = {
    "LN-1001": {
        "borrower_name": "Maria Garcia",
        "loan_amount": 350000,
        "interest_rate": 6.25,
        "term_months": 360,
        "property_address": "123 Oak St, Austin, TX 78701",
        "loan_type": "Conventional",
        "closing_date": "2026-11-15",
    },
    "LN-1002": {
        "borrower_name": "James Wilson",
        "loan_amount": 275000,
        "interest_rate": 6.875,
        "term_months": 360,
        "property_address": "88 Pine Ave, Denver, CO 80203",
        "loan_type": "FHA",
        "closing_date": "2026-11-20",
    },
    "LN-1003": {
        "borrower_name": "Priya Patel",
        "loan_amount": 452000,
        "interest_rate": 5.99,
        "term_months": 180,
        "property_address": "9 Lakeview Dr, Madison, WI 53703",
        "loan_type": "Conventional",
        "closing_date": "2026-11-22",
    },
    "LN-1004": {
        "borrower_name": "Emily Chen",
        "loan_amount": 510000,
        "interest_rate": 6.5,
        "term_months": 360,
        "property_address": "742 Maple Rd, Portland, OR 97205",
        "loan_type": "Jumbo",
        "closing_date": "2026-11-10",
    },
    "LN-1005": {
        "borrower_name": "Robert Johnson",
        "loan_amount": 198500,
        "interest_rate": 6.125,
        "term_months": 360,
        "property_address": "456 Elm Street, Columbus, OH 43215",
        "loan_type": "VA",
        "closing_date": "2026-11-25",
    },
    "LN-1006": {
        "borrower_name": "David Kim",
        "loan_amount": 320000,
        "interest_rate": 6.375,
        "term_months": 360,
        "property_address": "15 Birch Ln, Raleigh, NC 27601",
        "loan_type": "Conventional",
        "closing_date": "2026-11-28",
    },
}


# ---------------------------------------------------------------------------
# Source 2: OCR of the signed loan documents (pretend OCR output)
# Includes a few typical OCR misreads.
# ---------------------------------------------------------------------------
OCR_DOCUMENT = {
    "LN-1001": {
        "borrower_name": "Maria Garcia",
        "loan_amount": 350000,
        "interest_rate": 6.25,
        "term_months": 360,
        "property_address": "123 Oak St, Austin, TX 78701",
        "loan_type": "Conventional",
        "closing_date": "2026-11-15",
    },
    "LN-1002": {
        "borrower_name": "Jarnes Wilson",          # OCR misread "m" as "rn"
        "loan_amount": 275000,
        "interest_rate": 6.785,                     # OCR swapped digits
        "term_months": 360,
        "property_address": "88 Pine Ave, Denver, CO 80203",
        "loan_type": "FHA",
        "closing_date": "2026-11-20",
    },
    "LN-1003": {
        "borrower_name": "Priya Patel",
        "loan_amount": 452000,
        "interest_rate": 5.99,
        "term_months": 180,
        "property_address": "9 Lakeview Dr, Madison, WI 53703",
        "loan_type": "Conventional",
        "closing_date": "2026-11-22",
    },
    "LN-1004": {
        "borrower_name": "Emily Chen",
        "loan_amount": 510000,
        "interest_rate": 6.5,
        "term_months": 360,
        "property_address": "742 Maple Rd, Portland, OR 97205",
        "loan_type": "Jumbo",
        "closing_date": "2026-11-10",
    },
    "LN-1005": {
        "borrower_name": "Robert Johnson",
        "loan_amount": 198500,
        "interest_rate": 6.125,
        "term_months": 360,
        "property_address": "456 Elm St, Columbus, OH 43215",   # abbreviation differs
        "loan_type": "VA",
        "closing_date": "2026-11-25",
    },
    "LN-1006": {
        "borrower_name": "David Kim",
        "loan_amount": 320000,
        "interest_rate": 6.375,
        "term_months": 360,
        "property_address": "15 Birch Ln, Raleigh, NC 27601",
        "loan_type": "Conventional",
        "closing_date": "2026-11-28",
    },
}


# ---------------------------------------------------------------------------
# Source 3: ODS database (pretend result of a SQL query)
# ---------------------------------------------------------------------------
ODS_DATABASE = {
    "LN-1001": {
        "borrower_name": "Maria Garcia",
        "loan_amount": 350000,
        "interest_rate": 6.25,
        "term_months": 360,
        "property_address": "123 Oak St, Austin, TX 78701",
        "loan_type": "Conventional",
        "closing_date": "2026-11-15",
    },
    "LN-1002": {
        "borrower_name": "James Wilson",
        "loan_amount": 275000,
        "interest_rate": 6.875,
        "term_months": 360,
        "property_address": "88 Pine Ave, Denver, CO 80203",
        "loan_type": "FHA",
        "closing_date": "2026-11-20",
    },
    "LN-1003": {
        "borrower_name": "Priya Patel",
        "loan_amount": 425000,                      # keying error in ODS
        "interest_rate": 5.99,
        "term_months": 180,
        "property_address": "9 Lakeview Dr, Madison, WI 53703",
        "loan_type": "Conventional",
        "closing_date": None,                       # missing in ODS
    },
    "LN-1004": {
        "borrower_name": "Emily Chen",
        "loan_amount": 510000,
        "interest_rate": 6.5,
        "term_months": 360,
        "property_address": "742 Maple Rd, Portland, OR 97205",
        "loan_type": "Jumbo",
        "closing_date": "2026-11-10",
    },
    "LN-1005": {
        "borrower_name": "Robert Johnson",
        "loan_amount": 198500,
        "interest_rate": 6.125,
        "term_months": 360,
        "property_address": "456 Elm Street, Columbus, OH 43215",
        "loan_type": "VA",
        "closing_date": "2026-11-25",
    },
    "LN-1006": {
        "borrower_name": "David Kim",
        "loan_amount": 320000,
        "interest_rate": 6.375,
        "term_months": 360,
        "property_address": "15 Birch Ln, Raleigh, NC 27601",
        "loan_type": "Conventional",
        "closing_date": "2026-11-28",
    },
}


# ---------------------------------------------------------------------------
# Onboarded loans (used by the Change Reporting app)
# When a loan is marked "Reviewed", a copy of its ODS record is stored here.
# Two loans start out already reviewed, with the changes below applied.
# ---------------------------------------------------------------------------
ONBOARDED_LOANS = {
    "LN-1001": {**ODS_DATABASE["LN-1001"], "interest_rate": 6.125, "loan_amount": 341250},
    "LN-1004": {**ODS_DATABASE["LN-1004"], "borrower_name": "Emily Chen-Park",
                "loan_amount": 495000, "interest_rate": 7.25},
}


# ---------------------------------------------------------------------------
# Change log: changes made to onboarded loans by other systems.
# Each change has a review status: "Pending Review", "Approved" or "Flagged".
# ---------------------------------------------------------------------------
def change(id, loan_id, field, old_value, new_value, changed_by, changed_at,
           status="Pending Review", reason=None, reviewed_by=None, reviewed_at=None):
    return {
        "id": id, "loan_id": loan_id, "field": field,
        "old_value": old_value, "new_value": new_value,
        "changed_by": changed_by, "changed_at": changed_at,
        "status": status, "reason": reason,
        "reviewed_by": reviewed_by, "reviewed_at": reviewed_at,
    }


CHANGE_LOG = [
    change(1, "LN-1004", "loan_amount", 510000, 495000, "Servicing System", "2026-11-18T09:30:00",
           status="Approved", reason="Loan amount decreased as expected",
           reviewed_by="j.martinez", reviewed_at="2026-11-19T08:10:00"),
    change(2, "LN-1001", "interest_rate", 6.25, 6.125, "Loss Mitigation System", "2026-11-24T14:05:00"),
    change(3, "LN-1004", "interest_rate", 6.5, 7.25, "Servicing System", "2026-11-27T16:20:00",
           status="Flagged", reviewed_by="j.martinez", reviewed_at="2026-11-28T09:00:00"),
    change(4, "LN-1004", "borrower_name", "Emily Chen", "Emily Chen-Park", "Customer Portal", "2026-12-01T11:45:00"),
    change(5, "LN-1001", "loan_amount", 350000, 341250, "Payment System", "2026-12-02T10:00:00"),
]

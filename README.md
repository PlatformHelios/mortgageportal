# Mortgage Portal (Proof of Concept)

A simple model of a mortgage portal with two apps for two groups of users.
**All data is fake and kept in memory. There are no real systems or OCR.**

| App | URL | Who uses it | What it does |
|-----|-----|-------------|--------------|
| **Loan Onboarding** | `http://localhost:5173/#/onboarding` | Onboarding / QC team | Compares each loan across 3 sources (Mortgage App, OCR Document, ODS Database), flags issues, and lets a reviewer mark clean loans as reviewed |
| **Change Reporting** | `http://localhost:5173/#/changes` | Servicing / reporting team | Reports every change other systems make to an onboarded loan (date, field, old and new values), reviewed daily after the data upload. Flagged changes are listed at the top. Reviewers approve each change with a reason or flag it for further review. Nobody edits loans here |

## Screenshots

**Loan Onboarding: a loan with issues.** The OCR misread the borrower name and interest rate, so those rows are flagged and the loan can't be marked reviewed.

![Loan Onboarding: issues found](docs/screenshots/onboarding-issues-found.png)

**Loan Onboarding: no issues found.** All three sources agree, so the **Mark as reviewed** button is available.

![Loan Onboarding: no issues found](docs/screenshots/onboarding-no-issues.png)

**Change Reporting.** Flagged changes are listed at the top. Below them, the full report shows every change with **Approve** and **Flag for review** buttons.

![Change Reporting](docs/screenshots/change-report.png)

**Approve popup.** The reviewer picks a reason, then clicks Approve or Cancel.

![Approve popup](docs/screenshots/approve-popup.png)

## How it fits together

```
 Browser (React)                     FastAPI                          Mock data (Python dicts)
 ───────────────                     ───────                          ────────────────────────
 Loan Onboarding app  ──/api/onboarding/...──►  onboarding.py  ──►  MORTGAGE_APP, OCR_DOCUMENT, ODS_DATABASE
 Change Reporting app ──/api/changes/...─────►  changes.py     ──►  ONBOARDED_LOANS, CHANGE_LOG
```

Each loan in App 1 has one of three statuses:

| Status | Meaning |
|--------|---------|
| **Issues Found** | At least one field doesn't match across the 3 sources (or is missing) |
| **No Issues Found** | Every field matches. The **Mark as reviewed** button is available |
| **Reviewed** | A reviewer has signed off on the loan |

The two apps are connected: when a loan is marked reviewed in App 1, its ODS record is copied into
`ONBOARDED_LOANS`, and it then appears in App 2.

Each change in App 2 has one of three statuses:

| Status | Meaning | Buttons |
|--------|---------|---------|
| **Pending Review** | New change from another system | **Approve**, **Flag for review** |
| **Flagged** | Needs further review | **Approve** |
| **Approved** | Signed off, with a reason. Final | none |

Clicking **Approve** opens a popup where the reviewer picks a reason, then clicks Approve or Cancel.
The reasons are in `APPROVAL_REASONS` in `backend/app/changes.py`:
- Updated user properties
- Loan amount decreased as expected
- Interest rate adjusted as expected

## Running it

You need Python 3.11+ and Node.js 20+. Use two terminals.

**Terminal 1: backend** (http://localhost:8000, API docs at http://localhost:8000/docs)
```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate          # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Terminal 2: frontend** (http://localhost:5173)
```powershell
cd frontend
npm install
npm run dev
```

Run the backend tests with `pytest` from the `backend` folder.

Restarting the backend resets all data.

## Project layout

```
backend/
  app/
    main.py          Creates the FastAPI app and plugs in the two routers
    mock_data.py     All fake data: the 3 sources, onboarded loans, change log
    onboarding.py    App 1 API: compare sources, mark a loan reviewed
    changes.py       App 2 API: list changes, approve or flag a change
  tests/test_api.py

frontend/
  src/
    App.jsx                       Top bar + switches between the two apps by URL
    api.js                        Every backend call in one place
    format.js                     Field labels and value formatting
    onboarding/OnboardingApp.jsx  App 1 screen
    changes/ChangesApp.jsx        App 2 screen
    styles.css                    All styling (plain CSS)
```

## API

| Method | Path | Purpose |
|--------|------|---------|
| GET  | `/api/onboarding/loans` | Onboarding queue with issue count and status |
| GET  | `/api/onboarding/loans/{loan_id}` | Field-by-field comparison of the 3 sources |
| POST | `/api/onboarding/loans/{loan_id}/review` | Mark a loan reviewed (only if no issues found) |
| GET  | `/api/changes/loans` | Reviewed loans with change counts and how many still need review |
| GET  | `/api/changes?loan_id=...` | Change report, newest first (filter is optional) |
| GET  | `/api/changes/reasons` | Approval reasons for the popup |
| POST | `/api/changes/{change_id}/approve` | Approve a change `{reason}` |
| POST | `/api/changes/{change_id}/flag` | Flag a change for further review |

## Demo script

1. **Loan Onboarding.** Click through the queue:
   - `LN-1001` / `LN-1004`: **Reviewed**. All three sources agree and they've already been signed off.
   - `LN-1002`: **Issues Found**. The OCR misread the name ("Jarnes") and swapped the rate digits (6.785).
   - `LN-1003`: **Issues Found**. The ODS has a keying error in the loan amount and no closing date.
   - `LN-1005`: **Issues Found**. "Elm Street" vs "Elm St". The comparison is strict, which raises the question of how much fuzzy matching the team wants.
   - `LN-1006`: **No Issues Found**. Ready for sign-off.
2. Open `LN-1006` and click **Mark as reviewed**. Its status changes to Reviewed.
3. **Change Reporting.** The **Flagged Changes** list at the top shows what still needs follow-up.
   Below it, the **Change Report** lists every change from the daily upload, in a mix of statuses:
   - Click **Approve** on the `LN-1001` interest rate change, pick "Interest rate adjusted as expected", and approve.
   - Click **Flag for review** on the `LN-1004` borrower name change. It moves into the Flagged Changes list.
   - Approve a flagged change. It drops off the Flagged Changes list.

## Where real integrations would go

Each mock source is a dict in `mock_data.py`. To go real, replace each one with a function
that fetches a loan:

- **Mortgage App**: call the loan origination system's API
- **OCR Document**: call an OCR service on the uploaded loan documents
- **ODS Database**: run a SQL query (e.g. with SQLAlchemy)
- **Onboarded loans / change log**: store them in a real database table instead of in memory
- **Incoming changes**: a feed from servicing systems (or a scheduled ODS comparison) adds rows to the change log

The comparison logic in `onboarding.py` (`normalize` and `compare_loan`) would stay the same.

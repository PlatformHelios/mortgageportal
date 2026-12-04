"""
Mortgage Portal API (proof of concept).

Run from the backend folder:
    uvicorn app.main:app --reload

Interactive API docs: http://localhost:8000/docs
"""

from fastapi import FastAPI

from app import changes, onboarding

app = FastAPI(title="Mortgage Portal API", description="Proof of concept - mock data only")

app.include_router(onboarding.router)  # App 1: /api/onboarding/...
app.include_router(changes.router)     # App 2: /api/changes/...


@app.get("/api/health")
def health():
    return {"status": "ok"}

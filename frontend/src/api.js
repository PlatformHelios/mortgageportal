// Every call to the backend goes through this file.

async function request(path, options = {}) {
  const response = await fetch(`/api${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await response.json();
  if (!response.ok) {
    // FastAPI puts error messages in "detail".
    throw new Error(typeof data.detail === "string" ? data.detail : "Request failed");
  }
  return data;
}

export const api = {
  // App 1: Loan Onboarding
  getOnboardingQueue: () => request("/onboarding/loans"),
  getComparison: (loanId) => request(`/onboarding/loans/${loanId}`),
  markReviewed: (loanId) => request(`/onboarding/loans/${loanId}/review`, { method: "POST" }),

  // App 2: Change Reporting
  getChanges: () => request("/changes"),
  getApprovalReasons: () => request("/changes/reasons"),
  approveChange: (changeId, reason) =>
    request(`/changes/${changeId}/approve`, { method: "POST", body: JSON.stringify({ reason }) }),
  flagChange: (changeId) => request(`/changes/${changeId}/flag`, { method: "POST" }),
};

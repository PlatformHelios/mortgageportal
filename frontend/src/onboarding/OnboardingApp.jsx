// App 1: Loan Onboarding
// Left: the queue of loans. Right: a field-by-field comparison of the three sources.

import { useEffect, useState } from "react";
import { api } from "../api.js";
import { FIELD_LABELS, formatValue } from "../format.js";

export default function OnboardingApp() {
  const [loans, setLoans] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [error, setError] = useState("");

  function loadQueue() {
    api.getOnboardingQueue().then(setLoans).catch((e) => setError(e.message));
  }

  useEffect(loadQueue, []);

  return (
    <div className="two-column">
      <section className="card">
        <h2>Onboarding Queue</h2>
        {error && <p className="error">{error}</p>}
        <table>
          <thead>
            <tr>
              <th>Loan</th>
              <th>Borrower</th>
              <th>Issues</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {loans.map((loan) => (
              <tr
                key={loan.loan_id}
                className={"clickable " + (loan.loan_id === selectedId ? "selected" : "")}
                onClick={() => setSelectedId(loan.loan_id)}
              >
                <td>{loan.loan_id}</td>
                <td>{loan.borrower_name}</td>
                <td>{loan.issues}</td>
                <td><StatusBadge status={loan.status} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section className="card">
        {selectedId ? (
          <LoanComparison loanId={selectedId} onReviewed={loadQueue} />
        ) : (
          <p className="muted">Select a loan to compare its three data sources.</p>
        )}
      </section>
    </div>
  );
}

function LoanComparison({ loanId, onReviewed }) {
  const [loan, setLoan] = useState(null);
  const [error, setError] = useState("");

  function loadLoan() {
    setError("");
    api.getComparison(loanId).then(setLoan).catch((e) => setError(e.message));
  }

  useEffect(loadLoan, [loanId]);

  async function handleReviewed() {
    try {
      await api.markReviewed(loanId);
      loadLoan();
      onReviewed();
    } catch (e) {
      setError(e.message);
    }
  }

  if (!loan) return <p className="muted">Loading…</p>;

  return (
    <>
      <div className="card-header">
        <h2>{loan.loan_id}</h2>
        <StatusBadge status={loan.status} />
      </div>
      {error && <p className="error">{error}</p>}

      <table>
        <thead>
          <tr>
            <th>Field</th>
            <th>Mortgage App</th>
            <th>OCR Document</th>
            <th>ODS Database</th>
            <th>Result</th>
          </tr>
        </thead>
        <tbody>
          {loan.fields.map((row) => (
            <tr key={row.field} className={row.match ? "" : "mismatch"}>
              <td><strong>{FIELD_LABELS[row.field]}</strong></td>
              <td>{formatValue(row.field, row.values.mortgage_app)}</td>
              <td>{formatValue(row.field, row.values.ocr_document)}</td>
              <td>{formatValue(row.field, row.values.ods_database)}</td>
              <td>{row.match ? "✔ Match" : "✖ Mismatch"}</td>
            </tr>
          ))}
        </tbody>
      </table>

      {/* Only loans with no issues can be marked as reviewed. */}
      <div className="actions">
        {loan.status === "No Issues Found" && (
          <button onClick={handleReviewed}>Mark as reviewed</button>
        )}
        {loan.status === "Issues Found" && (
          <p className="muted">Resolve the issues above before this loan can be reviewed.</p>
        )}
        {loan.status === "Reviewed" && <p className="muted">This loan has been reviewed.</p>}
      </div>
    </>
  );
}

function StatusBadge({ status }) {
  const style = {
    Reviewed: "badge-blue",
    "No Issues Found": "badge-green",
    "Issues Found": "badge-red",
  };
  return <span className={"badge " + style[status]}>{status}</span>;
}

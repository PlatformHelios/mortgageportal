// App 2: Change Reporting
// Shows changes made to onboarded loans by other systems (uploaded daily). Nobody edits loans here.
// A reviewer either approves each change (picking a reason) or flags it for further review.
// Top: flagged changes that still need follow-up. Below: every change.

import { useEffect, useState } from "react";
import { api } from "../api.js";
import { FIELD_LABELS, formatDate, formatValue } from "../format.js";

export default function ChangesApp() {
  const [changes, setChanges] = useState([]);
  const [approving, setApproving] = useState(null); // the change shown in the Approve popup
  const [error, setError] = useState("");

  function loadChanges() {
    api.getChanges().then(setChanges).catch((e) => setError(e.message));
  }

  useEffect(loadChanges, []);

  async function handleFlag(change) {
    try {
      await api.flagChange(change.id);
      loadChanges();
    } catch (e) {
      setError(e.message);
    }
  }

  async function handleApprove(reason) {
    try {
      await api.approveChange(approving.id, reason);
      setApproving(null);
      loadChanges();
    } catch (e) {
      setError(e.message);
    }
  }

  const flagged = changes.filter((c) => c.status === "Flagged");

  return (
    <>
      {error && <p className="error">{error}</p>}

      <section className="card flagged-card">
        <h2>Flagged Changes ({flagged.length})</h2>
        {flagged.length === 0 ? (
          <p className="muted">No changes are flagged for further review.</p>
        ) : (
          <ChangeTable changes={flagged} onApprove={setApproving} onFlag={handleFlag} />
        )}
      </section>

      <section className="card">
        <h2>Change Report</h2>
        {changes.length === 0 ? (
          <p className="muted">No changes recorded.</p>
        ) : (
          <ChangeTable changes={changes} onApprove={setApproving} onFlag={handleFlag} />
        )}
      </section>

      {approving && (
        <ApproveDialog
          change={approving}
          onApprove={handleApprove}
          onCancel={() => setApproving(null)}
        />
      )}
    </>
  );
}

// One table layout, used for both the flagged list and the full report.
function ChangeTable({ changes, onApprove, onFlag }) {
  return (
    <table>
      <thead>
        <tr>
          <th>Date</th>
          <th>Loan</th>
          <th>Field</th>
          <th>Old Value</th>
          <th>New Value</th>
          <th>Status</th>
          <th>Actions</th>
        </tr>
      </thead>
      <tbody>
        {changes.map((c) => (
          <tr key={c.id}>
            <td>{formatDate(c.changed_at)}</td>
            <td>{c.loan_id}</td>
            <td>{FIELD_LABELS[c.field]}</td>
            <td className="old-value">{formatValue(c.field, c.old_value)}</td>
            <td className="new-value">{formatValue(c.field, c.new_value)}</td>
            <td>
              <StatusBadge status={c.status} />
              {c.reason && <div className="muted">{c.reason}</div>}
              {c.reviewed_by && <div className="muted">by {c.reviewed_by}</div>}
            </td>
            <td className="row-actions">
              {c.status !== "Approved" && <button onClick={() => onApprove(c)}>Approve</button>}
              {c.status === "Pending Review" && (
                <button className="secondary" onClick={() => onFlag(c)}>Flag for review</button>
              )}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

// Popup: pick a reason, then Approve or Cancel.
function ApproveDialog({ change, onApprove, onCancel }) {
  const [reasons, setReasons] = useState([]);
  const [reason, setReason] = useState("");

  useEffect(() => {
    api.getApprovalReasons().then(setReasons);
  }, []);

  return (
    <div className="modal-backdrop">
      <div className="modal">
        <h2>Approve Change</h2>
        <p className="muted">
          {change.loan_id} · {FIELD_LABELS[change.field]}:{" "}
          {formatValue(change.field, change.old_value)} → {formatValue(change.field, change.new_value)}
        </p>

        <p><strong>Reason for approval</strong></p>
        {reasons.map((r) => (
          <label key={r} className="radio">
            <input
              type="radio"
              name="reason"
              value={r}
              checked={reason === r}
              onChange={() => setReason(r)}
            />
            {r}
          </label>
        ))}

        <div className="actions">
          <button className="secondary" onClick={onCancel}>Cancel</button>
          <button onClick={() => onApprove(reason)} disabled={!reason}>Approve</button>
        </div>
      </div>
    </div>
  );
}

function StatusBadge({ status }) {
  const style = { Approved: "badge-green", Flagged: "badge-red", "Pending Review": "badge-amber" };
  return <span className={"badge " + style[status]}>{status}</span>;
}

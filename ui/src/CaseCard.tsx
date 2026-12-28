import { useState } from "react";
import { api, label, TIERS, type AuditEvent, type Item, type Tier } from "./api";

const WRITES = ["approve_invoice", "send_correction_request", "route_to_buyer", "raise_dispute"];

interface Props { item: Item; approver: string; tier: Tier; onDecided: (message: string) => void }

export function CaseCard({ item, approver, tier, onDecided }: Props) {
  const [action, setAction] = useState(item.allowed_actions.includes(item.action) ? item.action : "");
  const [reason, setReason] = useState("");
  const [confirming, setConfirming] = useState<"approve" | "reject" | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [audit, setAudit] = useState<AuditEvent[] | null>(null);

  const underTier = TIERS.indexOf(tier) < TIERS.indexOf(item.tier);
  const ready = approver.trim() !== "" && reason.trim() !== "";
  const executed = (audit ?? []).filter(
    (e) => WRITES.includes(String(e.detail.tool)) && e.detail.status === "executed",
  );

  async function run(task: () => Promise<void>) {
    setBusy(true);
    setError("");
    try {
      await task();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }

  const submit = () =>
    run(async () => {
      const approve = confirming === "approve";
      setConfirming(null);
      // A rejection records the proposed action, not whatever the dropdown shows.
      await api.decide({
        case_id: item.case_id, approver, tier, approve, reason,
        action: approve ? action : item.action,
      });
      onDecided(`${item.case_id} ${approve ? "approved" : "rejected"}.`);
    });

  const toggleAudit = () =>
    audit ? setAudit(null) : run(async () => setAudit(await api.audit(item.case_id)));

  return (
    <article className="card">
      <header>
        <h2>{item.case_id}</h2>
        <strong>£{item.gross}</strong>
        <span className={`badge ${item.status}`}>{item.status}</span>
      </header>
      <dl>
        <div><dt>Supplier</dt><dd>{item.supplier}</dd></div>
        <div><dt>Proposed</dt><dd>{label(item.action)}</dd></div>
        <div><dt>Confidence</dt><dd>{item.score?.toFixed(2) ?? "not scored"}</dd></div>
        <div><dt>Needs</dt><dd>{label(item.tier)}</dd></div>
      </dl>
      <p>{item.rationale || "No rationale was recorded."}</p>
      {item.blocking.map((b) => <span key={b} className="badge">{label(b)}</span>)}

      {item.status === "pending" && (
        <div className="row">
          <label>Action
            <select value={action} onChange={(e) => { setAction(e.target.value); setConfirming(null); }}>
              <option value="">Choose action</option>
              {item.allowed_actions.filter((a) => a !== "escalate").map((a) => (
                <option key={a} value={a}>{label(a)}</option>
              ))}
            </select>
          </label>
          <label className="grow">Reason
            <input value={reason} maxLength={500} onChange={(e) => setReason(e.target.value)} />
          </label>
          <button className="primary" disabled={busy || !ready || !action}
            onClick={() => setConfirming("approve")}>Approve</button>
          <button disabled={busy || !ready} onClick={() => setConfirming("reject")}>Reject</button>
        </div>
      )}
      {item.status === "pending" && underTier && (
        <p className="note">Your tier is below {label(item.tier)}; the server will refuse a decision.</p>
      )}
      {confirming && (
        <div className="row note" role="group" aria-label="Confirm decision">
          <span>
            {confirming === "approve" ? `Approve “${label(action)}”` : "Reject"} for {item.case_id}?
          </span>
          <button className="primary" disabled={busy} onClick={submit}>Confirm</button>
          <button onClick={() => setConfirming(null)}>Cancel</button>
        </div>
      )}
      {error && <p className="error" role="alert">{error}</p>}

      <button className="link" aria-expanded={audit !== null} disabled={busy} onClick={toggleAudit}>
        {audit ? "Hide audit trail" : "Show audit trail"}
      </button>
      {executed.length > 0 && (
        <p className="note">
          A write already ran during the agent run ({executed.map((e) => label(String(e.detail.tool))).join(", ")}).
          A decision here does not undo it.
        </p>
      )}
      {audit && (
        <ol className="audit">
          {audit.map((e, i) => (
            <li key={i}>
              <time dateTime={e.at}>{new Date(e.at).toLocaleString("en-GB")}</time> <b>{label(e.event)}</b>
              <code>{JSON.stringify(e.detail)}</code>
            </li>
          ))}
        </ol>
      )}
    </article>
  );
}

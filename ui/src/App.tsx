import { useCallback, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";

interface Item {
  case_id: string;
  status: string;
  gross: string;
  supplier: string;
  action: string;
  score: number | null;
  tier: string;
  rationale: string;
  allowed_actions: string[];
  blocking: string[];
}
interface AuditEvent { at: string; event: string; detail: Record<string, unknown> }

const TIERS = ["ap_clerk", "ap_supervisor", "finance_manager", "finance_director"];

async function getJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, init);
  const body = await res.json();
  if (!res.ok) throw new Error(body.error ?? res.statusText);
  return body as T;
}

function Card({ item, approver, tier, reload }: {
  item: Item; approver: string; tier: string; reload: () => void;
}) {
  const [action, setAction] = useState(
    item.allowed_actions.includes(item.action) ? item.action : "",
  );
  const [reason, setReason] = useState("");
  const [error, setError] = useState("");
  const [audit, setAudit] = useState<AuditEvent[]>([]);

  async function decide(approve: boolean) {
    try {
      await getJson("/api/decide", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ case_id: item.case_id, approver, tier, approve, action, reason }),
      });
      reload();
    } catch (e) {
      setError((e as Error).message);
    }
  }

  return (
    <article>
      <h3>{item.case_id}: £{item.gross} ({item.supplier})</h3>
      <p>
        Proposed <b>{item.action}</b>; confidence {item.score?.toFixed(2) ?? "not scored"};
        needs {item.tier}; {item.status}
      </p>
      <p>{item.rationale}</p>
      {item.blocking.length > 0 && <p>Blocking: {item.blocking.join(", ")}</p>}
      {item.status === "pending" && (
        <>
          <select value={action} onChange={(e) => setAction(e.target.value)}>
            <option value="">Choose action</option>
            {item.allowed_actions.map((a) => <option key={a}>{a}</option>)}
          </select>
          <input placeholder="Reason" value={reason} onChange={(e) => setReason(e.target.value)} />
          <button onClick={() => decide(true)}>Approve</button>
          <button onClick={() => decide(false)}>Reject</button>
        </>
      )}
      <button onClick={() => getJson<AuditEvent[]>(`/api/audit/${item.case_id}`)
        .then(setAudit).catch((e: Error) => setError(e.message))}>Audit trail</button>
      {error && <p role="alert">{error}</p>}
      <ul>
        {audit.map((e, i) => <li key={i}>{e.at} {e.event} {JSON.stringify(e.detail)}</li>)}
      </ul>
    </article>
  );
}

function App() {
  const [items, setItems] = useState<Item[]>([]);
  const [status, setStatus] = useState("pending");
  const [approver, setApprover] = useState("Demo approver");
  const [tier, setTier] = useState(TIERS[0]);
  const [error, setError] = useState("");
  const reload = useCallback(() => {
    getJson<Item[]>("/api/items")
      .then((data) => { setItems(data); setError(""); })
      .catch(() => setError("Cannot reach the API. Is serve_queue.py running?"));
  }, []);
  useEffect(reload, [reload]);
  const shown = items.filter((i) => i.status === status);

  return (
    <main>
      <h1>Exception approvals</h1>
      <p>Synthetic data. The approver picker is a demo control, not a login.</p>
      <input value={approver} onChange={(e) => setApprover(e.target.value)} />
      <select value={tier} onChange={(e) => setTier(e.target.value)}>
        {TIERS.map((t) => <option key={t}>{t}</option>)}
      </select>
      <select value={status} onChange={(e) => setStatus(e.target.value)}>
        {["pending", "automatic", "approved", "rejected"].map((s) => <option key={s}>{s}</option>)}
      </select>
      {error && <p role="alert">{error}</p>}
      <p>{shown.length} {status}</p>
      {shown.map((i) => (
        <Card key={i.case_id} item={i} approver={approver} tier={tier} reload={reload} />
      ))}
    </main>
  );
}

createRoot(document.getElementById("root")!).render(<App />);

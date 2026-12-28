import { useCallback, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { api, label, STATUSES, TIERS, type Item, type Status, type Tier } from "./api";
import { CaseCard } from "./CaseCard";
import "./styles.css";

const PAGE = 20;
const SORTS = {
  case: (a: Item, b: Item) => a.case_id.localeCompare(b.case_id),
  amount: (a: Item, b: Item) => Number(b.gross) - Number(a.gross),
  confidence: (a: Item, b: Item) => (a.score ?? -1) - (b.score ?? -1),
};

function App() {
  const [items, setItems] = useState<Item[] | null>(null);
  const [status, setStatus] = useState<Status>("pending");
  const [approver, setApprover] = useState("Demo approver");
  const [tier, setTier] = useState<Tier>("ap_clerk");
  const [query, setQuery] = useState("");
  const [sort, setSort] = useState<keyof typeof SORTS>("case");
  const [page, setPage] = useState(0);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const reload = useCallback(async () => {
    try {
      setItems(await api.items());
      setError("");
    } catch (e) {
      setError(`Cannot load the queue: ${(e as Error).message}`);
    }
  }, []);
  useEffect(() => { void reload(); }, [reload]);

  const needle = query.trim().toLowerCase();
  const shown = (items ?? [])
    .filter((i) => i.status === status && `${i.case_id} ${i.supplier}`.toLowerCase().includes(needle))
    .sort(SORTS[sort]);
  const pages = Math.max(1, Math.ceil(shown.length / PAGE));
  const current = Math.min(page, pages - 1);

  return (
    <main>
      <h1>Exception approvals</h1>
      <p className="note">Demo on synthetic data. The approver fields are not a login.</p>
      <div className="row">
        <label>Approver<input value={approver} onChange={(e) => setApprover(e.target.value)} /></label>
        <label>Tier
          <select value={tier} onChange={(e) => setTier(e.target.value as Tier)}>
            {TIERS.map((t) => <option key={t} value={t}>{label(t)}</option>)}
          </select>
        </label>
        <label className="grow">Search case or supplier
          <input type="search" value={query} onChange={(e) => { setQuery(e.target.value); setPage(0); }} />
        </label>
        <label>Sort by
          <select value={sort} onChange={(e) => setSort(e.target.value as keyof typeof SORTS)}>
            <option value="case">Case</option>
            <option value="amount">Highest amount</option>
            <option value="confidence">Lowest confidence</option>
          </select>
        </label>
        <button onClick={() => void reload()}>Refresh</button>
      </div>
      <nav className="row" aria-label="Status">
        {STATUSES.map((s) => (
          <button key={s} aria-pressed={s === status} onClick={() => { setStatus(s); setPage(0); }}>
            {s} ({(items ?? []).filter((i) => i.status === s).length})
          </button>
        ))}
      </nav>
      {error && <p className="error" role="alert">{error}</p>}
      <p role="status">{message}</p>
      {items === null && !error && <p>Loading…</p>}
      {items !== null && shown.length === 0 && <p>No {status} cases match.</p>}
      {shown.slice(current * PAGE, (current + 1) * PAGE).map((i) => (
        <CaseCard key={i.case_id} item={i} approver={approver} tier={tier}
          onDecided={(m) => { setMessage(m); void reload(); }} />
      ))}
      {pages > 1 && (
        <nav className="row" aria-label="Pages">
          <button disabled={current === 0} onClick={() => setPage(current - 1)}>Previous</button>
          <span>Page {current + 1} of {pages}</span>
          <button disabled={current === pages - 1} onClick={() => setPage(current + 1)}>Next</button>
        </nav>
      )}
    </main>
  );
}

createRoot(document.getElementById("root")!).render(<App />);

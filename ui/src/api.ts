export const TIERS = ["ap_clerk", "ap_supervisor", "finance_manager", "finance_director"] as const;
export const STATUSES = ["pending", "approved", "rejected", "automatic"] as const;
export type Tier = (typeof TIERS)[number];
export type Status = (typeof STATUSES)[number];

export interface Item {
  case_id: string; status: Status; gross: string; supplier: string; action: string;
  score: number | null; tier: Tier; rationale: string; allowed_actions: string[]; blocking: string[];
}
export interface AuditEvent { at: string; event: string; detail: Record<string, unknown> }
export interface Decision {
  case_id: string; approver: string; tier: Tier; approve: boolean; action: string; reason: string;
}

export const label = (value: string) => value.replace(/_/g, " ");

async function request<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, { ...init, signal: AbortSignal.timeout(10_000) });
  const body = await res.json().catch(() => null);
  if (!res.ok || body === null) throw new Error(body?.error ?? `Request failed (${res.status})`);
  return body as T;
}

export const api = {
  items: () => request<Item[]>("/api/items"),
  audit: (id: string) => request<AuditEvent[]>(`/api/audit/${encodeURIComponent(id)}`),
  decide: (d: Decision) =>
    request<{ ok: true }>("/api/decide", {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(d),
    }),
};

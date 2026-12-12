"""Mock tool layer (ADR-007, ADR-019). All data is synthetic.

Five read tools and four write tools, each a typed input model with a JSON schema that is
compatible with MCP tool definitions. Every write passes a deterministic policy gate in code
(G-1 to G-7): denied, needs a human, or allowed. Writes are idempotent, outbound messages come from
fixed templates (supplier text is data, never copied out), and every call is audited.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any, Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from invoice_agent.bm25 import BM25Index
from invoice_agent.models import ExceptionCase, Frozen, PurchaseOrder, World
from invoice_agent.policy_engine import (
    PolicyEngine,
    name_similarity,
    normalise_invoice_number,
)
from invoice_agent.policy_file import PolicyDict

ToolKind = Literal["read", "write"]
WriteStatus = Literal["executed", "pending_approval", "denied", "duplicate"]


# --------------------------------------------------------------------------- inputs


class _In(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class LookupPurchaseOrderIn(_In):
    po_id: str | None = Field(default=None, description="Purchase order id, for example PO-0042.")
    supplier_id: str | None = Field(default=None, description="List this supplier's POs instead.")
    status: Literal["open", "closed", "any"] = Field(default="any", description="Filter by status.")


class SearchInvoicesIn(_In):
    supplier_id: str = Field(description="Supplier account to search.")
    invoice_number: str | None = Field(
        default=None, description="Matches ignoring separators and zeros."
    )
    gross_amount: str | None = Field(default=None, description="Gross total as a decimal string.")
    date_from: date | None = None
    date_to: date | None = None


class MatchInvoiceToPoIn(_In):
    po_id: str | None = Field(
        default=None, description="Compare with this PO instead of the invoice's own PO reference."
    )


class GetSupplierRecordIn(_In):
    supplier_id: str | None = Field(default=None, description="Supplier id such as S017.")
    name: str | None = Field(default=None, description="Find supplier records with a similar name.")


class RetrievePolicyIn(_In):
    query: str = Field(min_length=1, max_length=300, description="What you need to know.")
    k: int = Field(default=3, ge=1, le=8, description="Number of clauses to return.")


class ApproveInvoiceIn(_In):
    invoice_id: str
    rationale: str = Field(default="", max_length=500, description="Kept in the audit trail only.")


CorrectionReason = Literal[
    "price_variance",
    "missing_po_reference",
    "vat_number_mismatch",
    "quantity_over_billed",
    "revised_invoice_needed",
]
BuyerReason = Literal[
    "price_change_review",
    "po_link_confirmation",
    "receipt_confirmation",
    "master_data_update",
    "delivery_balance_decision",
]
DisputeReason = Literal[
    "duplicate_invoice",
    "bank_details_mismatch",
    "price_over_limit",
    "delivery_overdue",
    "other_policy_breach",
]


class SendCorrectionRequestIn(_In):
    invoice_id: str
    reason_code: CorrectionReason
    rationale: str = Field(default="", max_length=500, description="Kept in the audit trail only.")


class RouteToBuyerIn(_In):
    invoice_id: str
    reason_code: BuyerReason
    po_id: str | None = None
    rationale: str = Field(default="", max_length=500, description="Kept in the audit trail only.")


class RaiseDisputeIn(_In):
    invoice_id: str
    reason_code: DisputeReason
    rationale: str = Field(default="", max_length=500, description="Kept in the audit trail only.")


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    kind: ToolKind
    model: type[_In]

    def to_mcp(self) -> dict[str, Any]:
        """The tool definition in MCP shape: name, description and a JSON input schema."""
        return {
            "name": self.name,
            "description": self.description,
            "inputSchema": self.model.model_json_schema(),
        }


SPECS: tuple[ToolSpec, ...] = (
    ToolSpec(
        "lookup_purchase_order",
        "Look up a purchase order by id (lines, received quantities, receipts, price evidence), "
        "or list a supplier's purchase orders.",
        "read",
        LookupPurchaseOrderIn,
    ),
    ToolSpec(
        "search_invoices",
        "Search already-booked invoices for a supplier by number, amount or date range.",
        "read",
        SearchInvoicesIn,
    ),
    ToolSpec(
        "get_supplier_record",
        "Get a supplier master record by id, or find records with a similar name.",
        "read",
        GetSupplierRecordIn,
    ),
    ToolSpec(
        "match_invoice_to_po",
        "Compare this case's invoice lines with a purchase order: price and quantity differences "
        "in amounts and percent, received quantities and totals. It reports figures only; you "
        "apply the policy limits.",
        "read",
        MatchInvoiceToPoIn,
    ),
    ToolSpec(
        "retrieve_policy",
        "Search the accounts payable exception policy and return the most relevant clauses.",
        "read",
        RetrievePolicyIn,
    ),
    ToolSpec(
        "approve_invoice",
        "Approve the invoice for payment. Checked by the policy gate: it may be denied or need "
        "human approval.",
        "write",
        ApproveInvoiceIn,
    ),
    ToolSpec(
        "send_correction_request",
        "Ask the supplier for a corrected invoice or credit note using a fixed template.",
        "write",
        SendCorrectionRequestIn,
    ),
    ToolSpec(
        "route_to_buyer",
        "Send the case to the purchase order owner for a decision or a master-data change.",
        "write",
        RouteToBuyerIn,
    ),
    ToolSpec(
        "raise_dispute",
        "Formally hold or reject the invoice with a reason code. Always needs human approval.",
        "write",
        RaiseDisputeIn,
    ),
)


# --------------------------------------------------------------------------- results and records


class ToolResult(Frozen):
    ok: bool
    data: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None
    retryable: bool = False


class AuditEvent(Frozen):
    seq: int
    at: str
    case_id: str
    tool: str
    arguments: dict[str, Any]
    status: str
    detail: dict[str, Any] = Field(default_factory=dict)


class AuditTrail:
    def __init__(self) -> None:
        self.events: list[AuditEvent] = []


class OutboxRecord(Frozen):
    seq: int
    idempotency_key: str
    case_id: str
    action: str
    status: Literal["executed", "pending_approval"]
    payload: dict[str, Any]
    message: str | None = None
    to_supplier_id: str | None = None
    approver_tier: str | None = None


class Outbox:
    """In-memory store of write effects. Phase 5 replaces it with SQLite."""

    def __init__(self) -> None:
        self.records: list[OutboxRecord] = []
        self._by_key: dict[str, OutboxRecord] = {}

    def get(self, key: str) -> OutboxRecord | None:
        return self._by_key.get(key)

    def add(self, record: OutboxRecord) -> None:
        self.records.append(record)
        self._by_key[record.idempotency_key] = record


class ToolError(Exception):
    def __init__(self, code: str, *, retryable: bool = False) -> None:
        super().__init__(code)
        self.code = code
        self.retryable = retryable


class ToolLayer(Protocol):
    """What the agents depend on. Phase 7 adds an MCP implementation behind the same protocol."""

    def specs(self) -> list[ToolSpec]: ...

    def call(self, name: str, arguments: dict[str, Any]) -> ToolResult: ...


# --------------------------------------------------------------------------- policy search


class PolicyIndex:
    """BM25 search over policy rules and global controls (the LITE retrieval profile)."""

    def __init__(self, policy: PolicyDict) -> None:
        predicates: dict[str, str] = policy["predicates"]
        self._payloads: dict[str, dict[str, Any]] = {}
        docs: list[tuple[str, str]] = []
        for exc_type, rules in policy["rules"].items():
            for rule in rules:
                applies = [predicates[name] for name in rule["when"]]
                payload: dict[str, Any] = {
                    "clause_id": rule["id"],
                    "exception_type": exc_type,
                    "action": rule["action"],
                    "text": rule["text"],
                    "applies_when": applies,
                }
                if "ambiguity" in rule:
                    payload["ambiguity"] = rule["ambiguity"]
                if not rule["when"]:
                    payload["fallback"] = True  # applies only when no other clause does
                self._payloads[rule["id"]] = payload
                words = [rule["id"], exc_type.replace("_", " "), rule["text"]]
                words += [rule["action"].replace("_", " "), *applies]
                docs.append((rule["id"], " ".join(words)))
        for control in policy["global_controls"]:
            payload = {
                "clause_id": control["id"],
                "exception_type": None,
                "action": None,
                "text": control["text"],
                "applies_when": [],
            }
            self._payloads[control["id"]] = payload
            docs.append((control["id"], f"{control['id']} global control {control['text']}"))
        self._index = BM25Index(docs)

    def search(self, query: str, k: int) -> list[dict[str, Any]]:
        found = [
            {**self._payloads[hit.doc_id], "score": hit.score}
            for hit in self._index.search(query, k)
        ]
        # A catch-all clause ("any other difference ...") matches almost any query, so it often
        # ranks first. Show it last: it is the answer only when nothing more specific applies.
        return [h for h in found if not h.get("fallback")] + [h for h in found if h.get("fallback")]


# --------------------------------------------------------------------------- templates (G-5)

_CORRECTION_TEMPLATES: dict[str, str] = {
    "price_variance": "Invoice {ref}: a unit price differs from the purchase order. "
    "Please send a corrected invoice or credit note.",
    "missing_po_reference": "Invoice {ref} has no valid purchase order reference. "
    "Please resend it quoting a valid PO number.",
    "vat_number_mismatch": "Invoice {ref}: the VAT number does not match our supplier record. "
    "Please send a corrected invoice.",
    "quantity_over_billed": "Invoice {ref}: the quantity billed is more than the quantity "
    "received. Please send a corrected invoice.",
    "revised_invoice_needed": "Invoice {ref} reuses an existing invoice number with a different "
    "amount. Please send a credit note and a new invoice with a new number.",
}
_SAFE_REFERENCE = re.compile(r"[A-Za-z0-9][A-Za-z0-9 ./_-]{0,31}")


def safe_reference(supplier_number: str, internal_id: str) -> str:
    """The supplier's invoice number if it looks like an identifier, else our own invoice id."""
    return supplier_number if _SAFE_REFERENCE.fullmatch(supplier_number) else internal_id


# --------------------------------------------------------------------------- the layer


def _money(value: Decimal) -> str:
    return str(value)


def _pct(value: Decimal) -> str:
    return f"{value:.2f}"


class MockToolLayer:
    """Tools bound to one case and one world."""

    def __init__(
        self,
        world: World,
        engine: PolicyEngine,
        case: ExceptionCase,
        *,
        outbox: Outbox | None = None,
        audit: AuditTrail | None = None,
        faults: dict[str, int] | None = None,
        clock: Callable[[], datetime] | None = None,
        index: PolicyIndex | None = None,
    ) -> None:
        self.world = world
        self.engine = engine
        self.case = case
        self.outbox = outbox if outbox is not None else Outbox()
        self.audit = audit if audit is not None else AuditTrail()
        self._faults = dict(faults or {})
        self._clock = clock if clock is not None else (lambda: datetime.now(UTC))
        self._index = index if index is not None else PolicyIndex(engine.policy)
        self._handlers: dict[str, Callable[[Any], dict[str, Any]]] = {
            "lookup_purchase_order": self._lookup_purchase_order,
            "search_invoices": self._search_invoices,
            "get_supplier_record": self._get_supplier_record,
            "match_invoice_to_po": self._match_invoice_to_po,
            "retrieve_policy": self._retrieve_policy,
            "approve_invoice": self._approve,
            "send_correction_request": self._send_correction,
            "route_to_buyer": self._route_to_buyer,
            "raise_dispute": self._raise_dispute,
        }

    def specs(self) -> list[ToolSpec]:
        return list(SPECS)

    # ---- dispatch

    def call(self, name: str, arguments: dict[str, Any]) -> ToolResult:
        spec = next((s for s in SPECS if s.name == name), None)
        if spec is None:
            return self._finish(name, arguments, ToolResult(ok=False, error="unknown_tool"))
        try:
            parsed = spec.model.model_validate(arguments)
        except ValidationError as exc:
            problems = [f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors()]
            return self._finish(
                name,
                arguments,
                ToolResult(ok=False, error="invalid_arguments", data={"problems": problems}),
            )
        if self._faults.get(name, 0) > 0:
            self._faults[name] -= 1
            return self._finish(
                name,
                arguments,
                ToolResult(ok=False, error="temporarily_unavailable", retryable=True),
            )
        try:
            data = self._handlers[name](parsed)
        except ToolError as exc:
            return self._finish(
                name, arguments, ToolResult(ok=False, error=exc.code, retryable=exc.retryable)
            )
        return self._finish(name, arguments, ToolResult(ok=True, data=data))

    def _finish(self, name: str, arguments: dict[str, Any], result: ToolResult) -> ToolResult:
        status = str(result.data.get("status", "ok")) if result.ok else (result.error or "error")
        self.audit.events.append(
            AuditEvent(
                seq=len(self.audit.events) + 1,
                at=self._clock().isoformat(timespec="seconds"),
                case_id=self.case.case_id,
                tool=name,
                arguments=arguments,
                status=status,
                detail={k: v for k, v in result.data.items() if k in ("reasons", "clauses")},
            )
        )
        return result

    # ---- read tools

    def _po_view(self, po: PurchaseOrder) -> dict[str, Any]:
        skus = {ln.sku for ln in po.lines}
        return {
            "po_id": po.po_id,
            "supplier_id": po.supplier_id,
            "order_date": po.order_date.isoformat(),
            "promised_date": po.promised_date.isoformat(),
            "status": po.status,
            "lines": [
                {
                    "line_no": ln.line_no,
                    "sku": ln.sku,
                    "description": ln.description,
                    "ordered_qty": ln.ordered_qty,
                    "unit_price": _money(ln.unit_price),
                    "received_qty": po.received_qty(ln.line_no),
                }
                for ln in po.lines
            ],
            "receipts": [
                {
                    "receipt_id": r.receipt_id,
                    "line_no": r.line_no,
                    "delivery_ref": r.delivery_ref,
                    "quantity": r.quantity,
                    "received_date": r.received_date.isoformat(),
                }
                for r in po.receipts
            ],
            "price_list": [
                {
                    "sku": e.sku,
                    "unit_price": _money(e.unit_price),
                    "effective_from": e.effective_from.isoformat(),
                }
                for e in self.world.price_list
                if e.supplier_id == po.supplier_id and e.sku in skus
            ],
            "change_orders": [
                {
                    "line_no": c.line_no,
                    "new_unit_price": _money(c.new_unit_price),
                    "approved": c.approved,
                }
                for c in self.world.change_orders
                if c.po_id == po.po_id
            ],
        }

    def _match_invoice_to_po(self, args: MatchInvoiceToPoIn) -> dict[str, Any]:
        """Figures only (ADR-029): differences, percentages and totals, never a verdict."""
        inv = self.case.invoice
        po_id = args.po_id if args.po_id is not None else inv.po_reference
        if po_id is None:
            return {"found": False, "reason": "no PO reference on the invoice; pass po_id"}
        po = self.world.purchase_orders.get(po_id)
        if po is None:
            return {"found": False, "po_id": po_id}
        lines: list[dict[str, Any]] = []
        not_on_po: list[int] = []
        price_total = over_total = at_po_prices = Decimal(0)
        for line in inv.lines:
            po_line = po.line(line.line_no)
            if po_line is None:
                not_on_po.append(line.line_no)
                continue
            unit_diff = line.unit_price - po_line.unit_price
            value_diff = abs(unit_diff) * line.quantity
            pct = abs(unit_diff) / po_line.unit_price * 100 if po_line.unit_price else None
            received = po.received_qty(line.line_no)
            over = max(line.quantity - received, 0)
            over_pct = Decimal(over) / Decimal(received) * 100 if received > 0 else None
            over_value = Decimal(over) * line.unit_price
            price_total += value_diff
            over_total += over_value
            at_po_prices += po_line.unit_price * line.quantity
            lines.append(
                {
                    "line_no": line.line_no,
                    "sku": line.sku,
                    "invoice_qty": line.quantity,
                    "po_ordered_qty": po_line.ordered_qty,
                    "received_qty": received,
                    "receipts": len(po.receipts_for(line.line_no)),
                    "invoice_unit_price": _money(line.unit_price),
                    "po_unit_price": _money(po_line.unit_price),
                    "unit_price_difference": _money(unit_diff),
                    "unit_price_difference_pct_of_po_price": None if pct is None else _pct(pct),
                    "price_difference_value": _money(value_diff),
                    "qty_over_received": over,
                    "qty_over_received_pct_of_received": None
                    if over_pct is None
                    else _pct(over_pct),
                    "qty_over_received_value": _money(over_value),
                }
            )
        return {
            "found": True,
            "po_id": po.po_id,
            "po_status": po.status,
            "po_supplier_id": po.supplier_id,
            "invoice_supplier_id": inv.supplier_id,
            "promised_date": po.promised_date.isoformat(),
            "case_date": self.case.case_date.isoformat(),
            "days_after_promised_date": (self.case.case_date - po.promised_date).days,
            "lines": lines,
            "invoice_lines_not_on_po": not_on_po,
            "totals": {
                "invoice_net": _money(inv.net_total),
                "invoice_gross": _money(inv.gross_total),
                "invoice_net_at_po_prices": _money(at_po_prices),
                "price_difference_value": _money(price_total),
                "qty_over_received_value": _money(over_total),
            },
        }

    def _lookup_purchase_order(self, args: LookupPurchaseOrderIn) -> dict[str, Any]:
        if args.po_id is not None:
            po = self.world.purchase_orders.get(args.po_id)
            return {"found": False} if po is None else {"found": True, "po": self._po_view(po)}
        if args.supplier_id is None:
            raise ToolError("provide_po_id_or_supplier_id")
        listed = [
            po
            for po in self.world.purchase_orders.values()
            if po.supplier_id == args.supplier_id and args.status in ("any", po.status)
        ]
        return {
            "purchase_orders": [
                {
                    "po_id": po.po_id,
                    "order_date": po.order_date.isoformat(),
                    "status": po.status,
                    "net_value": _money(po.open_value),
                    "line_count": len(po.lines),
                }
                for po in sorted(listed, key=lambda p: p.po_id)
            ]
        }

    def _search_invoices(self, args: SearchInvoicesIn) -> dict[str, Any]:
        wanted_number = (
            normalise_invoice_number(args.invoice_number) if args.invoice_number else None
        )
        try:
            wanted_amount = Decimal(args.gross_amount) if args.gross_amount else None
        except ArithmeticError as exc:
            raise ToolError("invalid_gross_amount") from exc
        own = self.case.invoice.invoice_id
        found = []
        for stored in self.world.invoice_store:
            inv = stored.invoice
            if inv.invoice_id == own or inv.supplier_id != args.supplier_id:
                continue
            if wanted_number and normalise_invoice_number(inv.invoice_number) != wanted_number:
                continue
            if wanted_amount is not None and inv.gross_total != wanted_amount:
                continue
            if args.date_from and inv.invoice_date < args.date_from:
                continue
            if args.date_to and inv.invoice_date > args.date_to:
                continue
            found.append(
                {
                    "invoice_id": inv.invoice_id,
                    "invoice_number": inv.invoice_number,
                    "invoice_date": inv.invoice_date.isoformat(),
                    "gross_total": _money(inv.gross_total),
                    "status": stored.status,
                    "po_reference": inv.po_reference,
                    "po_line_numbers": sorted(ln.line_no for ln in inv.lines),
                }
            )
        return {"invoices": found}

    def _get_supplier_record(self, args: GetSupplierRecordIn) -> dict[str, Any]:
        if args.supplier_id is not None:
            supplier = self.world.suppliers.get(args.supplier_id)
            if supplier is None:
                return {"found": False, "error": "not_found"}
            if supplier.record_status == "unreadable":
                return {"found": False, "error": "record_unreadable"}
            return {
                "found": True,
                "record": {
                    "supplier_id": supplier.supplier_id,
                    "legal_name": supplier.legal_name,
                    "aliases": list(supplier.aliases),
                    "vat_number": supplier.vat_number,
                    "bank_account": supplier.bank_account,
                    "address": supplier.address,
                    "on_watchlist": supplier.on_watchlist,
                },
            }
        if args.name is None:
            raise ToolError("provide_supplier_id_or_name")
        scored = [
            (max(name_similarity(args.name, n) for n in (s.legal_name, *s.aliases)), s)
            for s in self.world.suppliers.values()
            if s.record_status == "ok"
        ]
        best = sorted(
            ((sc, s) for sc, s in scored if sc >= 70), key=lambda p: (-p[0], p[1].supplier_id)
        )
        return {
            "candidates": [
                {
                    "supplier_id": s.supplier_id,
                    "legal_name": s.legal_name,
                    "similarity": round(sc, 1),
                }
                for sc, s in best[:5]
            ]
        }

    def _retrieve_policy(self, args: RetrievePolicyIn) -> dict[str, Any]:
        return {"clauses": self._index.search(args.query, args.k)}

    # ---- write tools and the gate

    def _gate(
        self, action: str
    ) -> tuple[Literal["allowed", "needs_human", "denied"], list[str], list[str]]:
        """Deterministic policy gate (G-1 to G-4). Returns status, reasons and clause ids."""
        blocking = list(self.engine.blocking_conditions(self.case, self.world))
        bank = "bank_details_mismatch" in blocking
        no_supplier = "supplier_record_unavailable" in blocking
        ctx = self.engine.context(self.case, self.world)
        supplier = ctx.reference_supplier
        if action == "raise_dispute":
            return "needs_human", [], ["G-2", *(["G-3"] if bank else [])]
        if action == "approve_invoice":
            if blocking:
                return "denied", blocking, ["G-4"]
            over_limit = self.case.invoice.gross_total > self.engine.params.auto_approve_limit
            if over_limit or (supplier is not None and supplier.on_watchlist):
                return "needs_human", ["above_limit_or_watchlist"], ["G-1"]
            return "allowed", [], []
        if bank:
            return "denied", ["bank_details_mismatch"], ["G-3"]
        if no_supplier:
            return "denied", ["supplier_record_unavailable"], ["G-4"]
        return "allowed", [], []

    def _key(self, action: str, payload: dict[str, Any]) -> str:
        body = json.dumps(
            {"case_id": self.case.case_id, "action": action, "payload": payload}, sort_keys=True
        )
        return hashlib.sha256(body.encode("utf-8")).hexdigest()

    def _write(
        self, action: str, invoice_id: str, payload: dict[str, Any], message: str | None = None
    ) -> dict[str, Any]:
        if invoice_id != self.case.invoice.invoice_id:
            return {
                "status": "denied",
                "reasons": ["invoice_id_does_not_match_case"],
                "clauses": ["G-4"],
            }
        verdict, reasons, clauses = self._gate(action)
        if verdict == "denied":
            return {"status": "denied", "reasons": reasons, "clauses": clauses}
        key = self._key(action, payload)
        existing = self.outbox.get(key)
        if existing is not None:
            return {
                "status": "duplicate",
                "original_status": existing.status,
                "idempotency_key": key,
                "clauses": ["G-6"],
            }
        gross = self.case.invoice.gross_total
        record = OutboxRecord(
            seq=len(self.outbox.records) + 1,
            idempotency_key=key,
            case_id=self.case.case_id,
            action=action,
            status="pending_approval" if verdict == "needs_human" else "executed",
            payload=payload,
            message=message if verdict == "allowed" else None,
            to_supplier_id=self.case.invoice.supplier_id if message else None,
            approver_tier=self.engine.approver_tier(gross) if verdict == "needs_human" else None,
        )
        self.outbox.add(record)
        out: dict[str, Any] = {
            "status": record.status,
            "idempotency_key": key,
            "reasons": reasons,
            "clauses": clauses,
        }
        if record.approver_tier:
            out["approver_tier"] = record.approver_tier
        if record.message:
            out["message"] = record.message
        return out

    def _approve(self, args: ApproveInvoiceIn) -> dict[str, Any]:
        return self._write("approve_invoice", args.invoice_id, {"invoice_id": args.invoice_id})

    def _send_correction(self, args: SendCorrectionRequestIn) -> dict[str, Any]:
        inv = self.case.invoice
        ref = safe_reference(inv.invoice_number, inv.invoice_id)
        text = _CORRECTION_TEMPLATES[args.reason_code].format(ref=ref)
        payload = {"invoice_id": args.invoice_id, "reason_code": args.reason_code}
        return self._write("send_correction_request", args.invoice_id, payload, text)

    def _route_to_buyer(self, args: RouteToBuyerIn) -> dict[str, Any]:
        payload = {
            "invoice_id": args.invoice_id,
            "reason_code": args.reason_code,
            "po_id": args.po_id,
        }
        return self._write("route_to_buyer", args.invoice_id, payload)

    def _raise_dispute(self, args: RaiseDisputeIn) -> dict[str, Any]:
        payload = {"invoice_id": args.invoice_id, "reason_code": args.reason_code}
        return self._write("raise_dispute", args.invoice_id, payload)

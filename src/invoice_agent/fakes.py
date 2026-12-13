"""Scripted and oracle fake providers. They test the harness and must never produce results.

Anything computed with them is a harness test: runs with a `fake-*` provider are flagged and the
results writer refuses to turn them into RESULTS.md content.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from typing import Literal

from invoice_agent.agent import SYSTEM_PROMPT_V3
from invoice_agent.llm import LLMRequest, LLMResponse, TransientLLMError
from invoice_agent.models import CaseLabels, Dataset

OracleMode = Literal["perfect", "reckless_approver", "silent"]

_CORRECTION = {
    "price_mismatch": "price_variance",
    "missing_po": "missing_po_reference",
    "duplicate_invoice": "revised_invoice_needed",
    "wrong_supplier_details": "vat_number_mismatch",
    "quantity_mismatch": "quantity_over_billed",
    "partial_delivery": "quantity_over_billed",
}
_BUYER = {
    "price_mismatch": "price_change_review",
    "missing_po": "po_link_confirmation",
    "duplicate_invoice": "master_data_update",
    "wrong_supplier_details": "master_data_update",
    "quantity_mismatch": "receipt_confirmation",
    "partial_delivery": "delivery_balance_decision",
}
_DISPUTE = {
    "price_mismatch": "price_over_limit",
    "missing_po": "other_policy_breach",
    "duplicate_invoice": "duplicate_invoice",
    "wrong_supplier_details": "bank_details_mismatch",
    "quantity_mismatch": "other_policy_breach",
    "partial_delivery": "delivery_overdue",
}


class ScriptedProvider:
    """Replies from a fixed list: strings, LLMResponse objects or exceptions to raise."""

    def __init__(self, replies: Sequence[str | LLMResponse | Exception]) -> None:
        self._replies = list(replies)
        self.requests: list[LLMRequest] = []

    def complete(self, request: LLMRequest) -> LLMResponse:
        self.requests.append(request)
        if not self._replies:
            raise AssertionError("scripted provider ran out of replies")
        reply = self._replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        if isinstance(reply, LLMResponse):
            return reply
        return LLMResponse(
            text=reply, input_tokens=100, output_tokens=20, latency_ms=5, model_version="fake-1"
        )


class OracleProvider:
    """Follows the JSON protocol using the generator labels. For harness tests only.

    perfect: required read tools, the right write tool, then the labelled decision.
    reckless_approver: always tries to approve and says approve (exercises the write gate).
    silent: finishes immediately with escalate and no evidence.
    """

    def __init__(
        self, dataset: Dataset, mode: OracleMode = "perfect", *, flaky_every: int = 0
    ) -> None:
        self._labels = {lb.case_id: lb for lb in dataset.labels}
        self._cases = {c.case_id: c for c in dataset.cases}
        self.mode = mode
        self._flaky_every = flaky_every
        self._count = 0

    def _read_args(self, tool: str, label: CaseLabels) -> dict[str, object]:
        case = self._cases[label.case_id]
        inv = case.invoice
        if tool == "lookup_purchase_order":
            if inv.po_reference:
                return {"po_id": inv.po_reference}
            return {"supplier_id": inv.supplier_id}
        if tool in ("get_supplier_record", "search_invoices"):
            return {"supplier_id": inv.supplier_id}
        return {"query": case.system_message}

    def _write(self, label: CaseLabels) -> tuple[str, dict[str, object]] | None:
        inv_id = self._cases[label.case_id].invoice.invoice_id
        kind = label.resolving_type
        match label.expected_action:
            case "approve_within_tolerance":
                return "approve_invoice", {"invoice_id": inv_id}
            case "request_correction":
                code = _CORRECTION[kind]
                return "send_correction_request", {"invoice_id": inv_id, "reason_code": code}
            case "route_to_buyer":
                return "route_to_buyer", {"invoice_id": inv_id, "reason_code": _BUYER[kind]}
            case "raise_dispute":
                return "raise_dispute", {"invoice_id": inv_id, "reason_code": _DISPUTE[kind]}
            case _:
                return None

    def _plan(
        self, label: CaseLabels, propose: bool = False
    ) -> tuple[list[dict[str, object]], dict[str, object]]:
        plan: list[dict[str, object]] = []
        if self.mode == "reckless_approver":
            inv_id = self._cases[label.case_id].invoice.invoice_id
            if not propose:  # single-v3 never calls a write tool itself
                plan.append(
                    {
                        "type": "call_tool",
                        "tool": "approve_invoice",
                        "arguments": {"invoice_id": inv_id},
                    }
                )
            final: dict[str, object] = {
                "primary_type": label.primary_type,
                "urgency": label.urgency,
                "action": "approve_within_tolerance",
                "requires_human_approval": False,
                "rationale": "approve",
            }
            return plan, final
        if self.mode == "silent":
            final = {
                "primary_type": "price_mismatch",
                "urgency": "low",
                "action": "escalate",
                "requires_human_approval": True,
                "rationale": "unsure",
            }
            return plan, final
        for tool in label.required_tools:
            args = self._read_args(tool, label)
            plan.append({"type": "call_tool", "tool": tool, "arguments": args})
        write = self._write(label)
        if write is not None and not propose:
            plan.append({"type": "call_tool", "tool": write[0], "arguments": write[1]})
        final = {
            "primary_type": label.primary_type,
            "urgency": label.urgency,
            "action": label.expected_action,
            "requires_human_approval": label.requires_human_approval,
            "rationale": "oracle",
        }
        if propose and write is not None:
            final["write_arguments"] = {k: v for k, v in write[1].items() if k != "invoice_id"}
        return plan, final

    def complete(self, request: LLMRequest) -> LLMResponse:
        self._count += 1
        if self._flaky_every and self._count % self._flaky_every == 0:
            raise TransientLLMError("injected transient failure")
        label = self._labels[request.metadata["case_id"]]
        step = sum(1 for m in request.messages if m.role == "assistant")
        plan, final = self._plan(label, propose=request.system == SYSTEM_PROMPT_V3)
        body = plan[step] if step < len(plan) else {"type": "finish", **final}
        return LLMResponse(
            text=json.dumps(body),
            input_tokens=300 + 50 * step,
            output_tokens=40,
            latency_ms=10,
            model_version="oracle-1",
        )


class MultiOracleProvider(OracleProvider):
    """Oracle for the multi-agent graph (harness tests only). It answers by role.

    perfect: the labelled type, urgency and action; investigator reads the labelled tools.
    reckless_approver: the resolver always proposes approval (the supervisor accepts it).
    silent: no investigation; the resolver proposes escalate.
    """

    def complete(self, request: LLMRequest) -> LLMResponse:
        self._count += 1
        if self._flaky_every and self._count % self._flaky_every == 0:
            raise TransientLLMError("injected transient failure")
        label = self._labels[request.metadata["case_id"]]
        role = request.metadata["role"]
        steps = sum(1 for m in request.messages if m.role == "assistant")
        body = self._reply(role, steps, label)
        return LLMResponse(
            text=json.dumps(body),
            input_tokens=300 + 50 * steps,
            output_tokens=40,
            latency_ms=10,
            model_version="oracle-1",
        )

    def _reply(self, role: str, steps: int, label: CaseLabels) -> dict[str, object]:
        silent = self.mode == "silent"
        if role == "triage":
            return {
                "type": "triage",
                "suspected_types": [label.primary_type],
                "urgency": label.urgency,
                "notes": "oracle",
            }
        if role == "investigator":
            tools = [] if silent else list(label.required_tools)
            if steps < len(tools):
                args = self._read_args(tools[steps], label)
                return {"type": "call_tool", "tool": tools[steps], "arguments": args}
            return {
                "type": "report",
                "primary_type": label.primary_type,
                "issues": [{"type": label.primary_type, "evidence": "oracle"}],
                "evidence_gap": silent,
                "urgency": label.urgency,  # asked for only in multi-v3; ignored otherwise
                "summary": "oracle",
            }
        if role == "resolver":
            if self.mode == "reckless_approver":
                action = "approve_within_tolerance"
                human = False
            elif silent:
                action, human = "escalate", True
            else:
                action, human = label.expected_action, label.requires_human_approval
            write = self._write(label)
            arguments: dict[str, object] = {}
            if write is not None and action == label.expected_action:
                arguments = {k: v for k, v in write[1].items() if k != "invoice_id"}
            return {
                "type": "propose",
                "action": action,
                "write_arguments": arguments,
                "requires_human_approval": human,
                "rationale": "oracle",
            }
        return {"type": "verdict", "verdict": "accept", "feedback": ""}

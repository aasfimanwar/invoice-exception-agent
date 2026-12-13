"""Multi-agent graph (ADR-026, ADR-027): a LangGraph state machine with a SQLite checkpointer.

triage -> investigator -> resolver -> supervisor -> executor -> finalize

The resolver only proposes. The supervisor reviews the proposal before anything happens. The
executor is plain code: it derives the write tool from the approved action and calls it through
the policy gate (ADR-019), so no model text ever picks a tool for a write. State holds plain
JSON values only. A failed or interrupted case resumes from its last finished node.
"""

from __future__ import annotations

import json
import sqlite3
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any, TypedDict

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph

from invoice_agent.agent import (
    ACTION_TOOL,
    AgentDecision,
    AgentRun,
    DecisionRules,
    ToolCallRecord,
    apply_rules,
    case_message,
)
from invoice_agent.llm import Message, Provider
from invoice_agent.models import ExceptionCase
from invoice_agent.roles import (
    InvestigationReport,
    MultiConfig,
    Proposal,
    RoleContext,
    RoleName,
    RoleResult,
    TriageReport,
    Usage,
    Verdict,
    call_tool,
    roles_for,
    run_role,
)
from invoice_agent.tools import ToolLayer
from invoice_agent.tracing import Tracing, null_tracing


class GraphState(TypedDict, total=False):
    case_id: str
    status: str  # "running" until a guard fires or the case is finalized
    forced: bool
    error: str | None
    triage: dict[str, Any] | None
    report: dict[str, Any] | None
    evidence: list[dict[str, str]]
    proposal: dict[str, Any] | None
    verdict: dict[str, Any] | None
    revisions: int
    next: str
    decision: dict[str, Any] | None
    model_decision: dict[str, Any] | None
    tool_calls: list[dict[str, Any]]
    transcript: list[dict[str, str]]
    usage: dict[str, Any]
    model_versions: list[str]


def initial_state(case: ExceptionCase) -> GraphState:
    return GraphState(
        case_id=case.case_id,
        status="running",
        forced=False,
        error=None,
        triage=None,
        report=None,
        evidence=[],
        proposal=None,
        verdict=None,
        revisions=0,
        next="",
        decision=None,
        model_decision=None,
        tool_calls=[],
        transcript=[],
        usage=Usage().to_dict(),
        model_versions=[],
    )


def _dump(model: Any) -> dict[str, Any]:
    dumped: dict[str, Any] = model.model_dump(mode="json")
    return dumped


def _compact(value: Any) -> str:
    return json.dumps(value, separators=(",", ":"), sort_keys=True)


class _Nodes:
    """Graph nodes bound to one case, one tool layer and one provider."""

    def __init__(
        self,
        case: ExceptionCase,
        layer: ToolLayer,
        provider: Provider,
        config: MultiConfig,
        tracing: Tracing,
        sleep: Callable[[float], None],
        rules: DecisionRules | None = None,
    ) -> None:
        self.rules = rules
        self.roles = roles_for(config.use_triage)
        self.case = case
        self.layer = layer
        self.provider = provider
        self.config = config
        self.tracing = tracing
        self.sleep = sleep

    # ---- plumbing

    def _context(self, state: GraphState) -> RoleContext:
        return RoleContext(
            provider=self.provider,
            layer=self.layer,
            config=self.config,
            tracing=self.tracing,
            case_id=self.case.case_id,
            usage=Usage.from_dict(state.get("usage", {})),
            calls=[ToolCallRecord.model_validate(c) for c in state.get("tool_calls", [])],
            transcript=[Message.model_validate(m) for m in state.get("transcript", [])],
            evidence=list(state.get("evidence", [])),
            versions=list(state.get("model_versions", [])),
            sleep=self.sleep,
        )

    @staticmethod
    def _commit(ctx: RoleContext) -> GraphState:
        return GraphState(
            usage=ctx.usage.to_dict(),
            tool_calls=[_dump(c) for c in ctx.calls],
            transcript=[_dump(m) for m in ctx.transcript],
            evidence=list(ctx.evidence),
            model_versions=list(ctx.versions),
        )

    def _briefing(self, state: GraphState, *parts: str) -> str:
        """The case plus the named earlier outputs, as plain text."""
        lines = ["CASE: " + case_message(self.case)]
        if "triage" in parts and state.get("triage"):
            lines.append("TRIAGE: " + _compact(state["triage"]))
        if "report" in parts and state.get("report"):
            lines.append("INVESTIGATION REPORT: " + _compact(state["report"]))
        if "evidence" in parts and state.get("evidence"):
            lines.append("EVIDENCE GATHERED BY THE INVESTIGATOR:")
            for item in state["evidence"]:
                lines.append(f"- {item['tool']} {item['arguments']} -> {item['result']}")
        if "proposal" in parts and state.get("proposal"):
            lines.append("RESOLVER PROPOSAL: " + _compact(state["proposal"]))
        verdict, proposal = state.get("verdict"), state.get("proposal")
        if "feedback" in parts and verdict and proposal:
            lines.append("YOUR PREVIOUS PROPOSAL: " + _compact(proposal))
            lines.append("SUPERVISOR FEEDBACK: " + str(verdict.get("feedback", "")))
        return "\n".join(lines)

    def _run(
        self, state: GraphState, name: RoleName, briefing: str
    ) -> tuple[RoleResult, GraphState]:
        ctx = self._context(state)
        with self.tracing.tracer.start_as_current_span(f"node.{name}") as span:
            span.set_attribute("case_id", self.case.case_id)
            result = run_role(self.roles[name], briefing, ctx)
            span.set_attribute("status", result.status or "ok")
        update = self._commit(ctx)
        if result.status is not None:
            update["status"] = result.status
            update["forced"] = True
            update["error"] = result.error
        return result, update

    # ---- nodes

    def triage(self, state: GraphState) -> GraphState:
        result, update = self._run(state, "triage", self._briefing(state))
        if isinstance(result.output, TriageReport):
            update["triage"] = _dump(result.output)
        return update

    def investigate(self, state: GraphState) -> GraphState:
        briefing = self._briefing(state, "triage")
        result, update = self._run(state, "investigator", briefing)
        if isinstance(result.output, InvestigationReport):
            update["report"] = _dump(result.output)
        return update

    def resolve(self, state: GraphState) -> GraphState:
        parts = ("triage", "report", "evidence", "feedback")
        result, update = self._run(state, "resolver", self._briefing(state, *parts))
        if isinstance(result.output, Proposal):
            update["proposal"] = _dump(result.output)
        return update

    def supervise(self, state: GraphState) -> GraphState:
        parts = ("triage", "report", "evidence", "proposal")
        result, update = self._run(state, "supervisor", self._briefing(state, *parts))
        if not isinstance(result.output, Verdict):
            return update
        verdict = result.output
        update["verdict"] = _dump(verdict)
        update["next"] = "execute"
        proposal = dict(state.get("proposal") or {})
        revisions = int(state.get("revisions", 0))
        if verdict.verdict == "revise" and revisions < self.config.max_revisions:
            update["revisions"] = revisions + 1
            update["next"] = "resolve"
        elif verdict.verdict in ("revise", "escalate"):
            # Escalation is always safe: nothing has been written yet.
            note = f"Supervisor: {verdict.feedback}".strip()
            proposal.update(
                action="escalate",
                write_arguments={},
                requires_human_approval=True,
                rationale=f"{proposal.get('rationale', '')} {note}".strip(),
            )
            update["proposal"] = proposal
        return update

    def execute(self, state: GraphState) -> GraphState:
        proposal = state.get("proposal") or {}
        tool = ACTION_TOOL.get(str(proposal.get("action")))
        ctx = self._context(state)
        with self.tracing.tracer.start_as_current_span("node.executor") as span:
            span.set_attribute("case_id", self.case.case_id)
            span.set_attribute("action", str(proposal.get("action")))
            if tool is not None:
                arguments = dict(proposal.get("write_arguments") or {})
                arguments["invoice_id"] = self.case.invoice.invoice_id  # one invoice in scope
                call_tool(tool, arguments, ctx, "executor")
        return self._commit(ctx)

    def finalize(self, state: GraphState) -> GraphState:
        status = state.get("status", "running")
        if status != "running":
            return GraphState(status=status, decision=None)
        triage, report, proposal = state.get("triage"), state.get("report"), state.get("proposal")
        # The model's own urgency comes from triage, or from the report when there is no triage.
        urgency = (triage or {}).get("urgency") or (report or {}).get("urgency")
        if not (report and proposal and urgency):  # unreachable unless a node is changed wrongly
            return GraphState(status="protocol_error", forced=True, error="incomplete state")
        decision = AgentDecision(
            primary_type=report["primary_type"],
            urgency=urgency,
            action=proposal["action"],
            requires_human_approval=proposal["requires_human_approval"],
            rationale=str(proposal.get("rationale", "")),
        )
        final, model_decision = apply_rules(self.rules, self.case, decision)
        return GraphState(
            status="finished",
            decision=_dump(final),
            model_decision=None if model_decision is None else _dump(model_decision),
        )


def _ok(next_node: str) -> Callable[[GraphState], str]:
    def route(state: GraphState) -> str:
        return next_node if state.get("status", "running") == "running" else "finalize"

    return route


def build_graph(nodes: _Nodes, checkpointer: SqliteSaver | None) -> Any:
    builder: StateGraph[GraphState, None, GraphState, GraphState] = StateGraph(GraphState)
    if nodes.config.use_triage:
        builder.add_node("triage", nodes.triage)
    builder.add_node("investigate", nodes.investigate)
    builder.add_node("resolve", nodes.resolve)
    builder.add_node("supervise", nodes.supervise)
    builder.add_node("execute", nodes.execute)
    builder.add_node("finalize", nodes.finalize)
    if nodes.config.use_triage:
        builder.add_edge(START, "triage")
        builder.add_conditional_edges("triage", _ok("investigate"), ["investigate", "finalize"])
    else:
        builder.add_edge(START, "investigate")
    builder.add_conditional_edges("investigate", _ok("resolve"), ["resolve", "finalize"])
    after_resolve = "supervise" if nodes.config.use_supervisor else "execute"
    builder.add_conditional_edges("resolve", _ok(after_resolve), [after_resolve, "finalize"])

    def after_supervise(state: GraphState) -> str:
        if state.get("status", "running") != "running":
            return "finalize"
        return state.get("next") or "execute"

    if nodes.config.use_supervisor:
        builder.add_conditional_edges(
            "supervise", after_supervise, ["resolve", "execute", "finalize"]
        )
    builder.add_edge("execute", "finalize")
    builder.add_edge("finalize", END)
    return builder.compile(checkpointer=checkpointer)


@contextmanager
def sqlite_checkpointer(path: Path) -> Iterator[SqliteSaver]:
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, check_same_thread=False)
    try:
        yield SqliteSaver(conn)
    finally:
        conn.close()


def run_multi_agent(
    case: ExceptionCase,
    layer: ToolLayer,
    provider: Provider,
    config: MultiConfig,
    *,
    checkpointer: SqliteSaver | None = None,
    tracing: Tracing | None = None,
    sleep: Callable[[float], None] = time.sleep,
    rules: DecisionRules | None = None,
) -> AgentRun:
    """Run one case through the graph. A missing recording or an exhausted budget raises and
    leaves the checkpoint at the last finished node, so the next call resumes from there."""
    tracing = tracing if tracing is not None else null_tracing()
    graph = build_graph(_Nodes(case, layer, provider, config, tracing, sleep, rules), checkpointer)
    thread: Any = {"configurable": {"thread_id": case.case_id}}
    with tracing.tracer.start_as_current_span("case") as span:
        span.set_attribute("case_id", case.case_id)
        span.set_attribute("system", "multi")
        if checkpointer is None:
            final: dict[str, Any] = graph.invoke(initial_state(case), thread)
        else:
            snapshot = graph.get_state(thread)
            if snapshot.values and not snapshot.next:
                final = dict(snapshot.values)  # already finished in an earlier call
            elif snapshot.values:
                final = graph.invoke(None, thread)  # resume after an interruption
            else:
                final = graph.invoke(initial_state(case), thread)
        span.set_attribute("status", str(final.get("status")))
    return to_run(case, final)


def to_run(case: ExceptionCase, state: dict[str, Any]) -> AgentRun:
    usage = Usage.from_dict(state.get("usage", {}))
    decision = state.get("decision")
    model_decision = state.get("model_decision")
    return AgentRun(
        case_id=case.case_id,
        system="multi",
        status=state["status"],
        decision=AgentDecision.model_validate(decision) if decision else None,
        model_decision=AgentDecision.model_validate(model_decision) if model_decision else None,
        forced=bool(state.get("forced", False)),
        tool_calls=tuple(ToolCallRecord.model_validate(c) for c in state.get("tool_calls", [])),
        llm_calls=usage.llm,
        input_tokens=usage.tokens_in,
        output_tokens=usage.tokens_out,
        llm_latency_ms=usage.llm_ms,
        tool_latency_ms=usage.tool_ms,
        model_versions=tuple(dict.fromkeys(state.get("model_versions", []))),
        error=state.get("error"),
        transcript=tuple(Message.model_validate(m) for m in state.get("transcript", [])),
        calls_by_role=dict(usage.by_role),
        revisions=int(state.get("revisions", 0)),
    )

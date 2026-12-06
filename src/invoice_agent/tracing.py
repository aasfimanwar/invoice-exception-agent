"""OpenTelemetry tracing with a local JSONL exporter (ADR-027).

Spans carry names, timings, token counts, tool names and statuses. They never carry prompt text,
tool payloads or keys. A run writes `traces.jsonl` next to its other files. Exporting the same
spans to Langfuse is a later, optional step (ADR-009); the code only talks to the OpenTelemetry
API, so adding an exporter does not touch the graph.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from opentelemetry.sdk.trace import ReadableSpan, TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, SpanExporter, SpanExportResult
from opentelemetry.trace import NoOpTracer, Tracer


class JsonlSpanExporter(SpanExporter):
    """Append one JSON line per finished span."""

    def __init__(self, path: Path) -> None:
        self._path = path

    def export(self, spans: Sequence[ReadableSpan]) -> SpanExportResult:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        lines = []
        for span in spans:
            context = span.get_span_context()
            start = span.start_time or 0
            end = span.end_time or start
            lines.append(
                json.dumps(
                    {
                        "name": span.name,
                        "trace_id": f"{context.trace_id:032x}" if context else "",
                        "span_id": f"{context.span_id:016x}" if context else "",
                        "parent_id": f"{span.parent.span_id:016x}" if span.parent else None,
                        "start_ns": start,
                        "duration_ms": round((end - start) / 1_000_000, 3),
                        "status": span.status.status_code.name,
                        "attributes": dict(span.attributes or {}),
                    },
                    sort_keys=True,
                    default=str,
                )
            )
        if lines:
            with self._path.open("a", encoding="utf-8", newline="\n") as handle:
                handle.write("\n".join(lines) + "\n")
        return SpanExportResult.SUCCESS

    def shutdown(self) -> None:
        return None


@dataclass(frozen=True)
class Tracing:
    """A tracer plus the provider that owns it (None for the no-op tracer)."""

    tracer: Tracer
    provider: TracerProvider | None = None

    def close(self) -> None:
        if self.provider is not None:
            self.provider.shutdown()


def null_tracing() -> Tracing:
    return Tracing(NoOpTracer())


def file_tracing(path: Path) -> Tracing:
    """A private provider per run, so tests and runs never share global state."""
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(JsonlSpanExporter(path)))
    return Tracing(provider.get_tracer("invoice_agent"), provider)

"""MCP wrapper around the tool layer (Phase 7, ADR-007).

The server exposes exactly the tools of a ToolLayer: same names, descriptions and input schemas.
The policy gate stays inside the layer, so a write over MCP is gated exactly as a direct call.
Transports: stdio (a subprocess) or in-process. There is no network port.
"""

from __future__ import annotations

import asyncio
import json
import sys
import threading
from concurrent.futures import Future
from types import TracebackType
from typing import Any, Self

import mcp
from mcp import types
from mcp.server import lowlevel

from invoice_agent.policy_file import REPO_ROOT
from invoice_agent.tools import SPECS, ToolLayer, ToolResult, ToolSpec

SERVER_NAME = "invoice-exception-tools"


def _tool(spec: ToolSpec) -> types.Tool:
    annotations = types.ToolAnnotations(read_only_hint=spec.kind == "read")
    return types.Tool(**spec.to_mcp(), annotations=annotations)


def build_server(layer: ToolLayer) -> lowlevel.Server[Any]:
    """An MCP server for one tool layer. Arguments are validated by the layer, not the SDK."""

    async def list_tools(ctx: Any, params: Any) -> types.ListToolsResult:
        return types.ListToolsResult(tools=[_tool(s) for s in layer.specs()])

    async def call_tool(ctx: Any, params: types.CallToolRequestParams) -> types.CallToolResult:
        result = layer.call(params.name, dict(params.arguments or {}))
        payload = result.model_dump(mode="json")
        return types.CallToolResult(
            content=[types.TextContent(text=json.dumps(payload, sort_keys=True))],
            structured_content=payload,
            is_error=not result.ok,
        )

    return lowlevel.Server(
        SERVER_NAME, version="0.1.0", on_list_tools=list_tools, on_call_tool=call_tool
    )


async def serve_stdio(layer: ToolLayer) -> None:
    """Run the server on this process's stdin and stdout. Never print to stdout while it runs."""
    server = build_server(layer)
    async with mcp.stdio_server() as (read, write):
        await server.run(read, write, server.create_initialization_options())


class McpToolLayer:
    """A ToolLayer whose calls travel over MCP: a synchronous front for the async client."""

    def __init__(
        self,
        target: lowlevel.Server[Any] | mcp.StdioServerParameters,
        *,
        timeout: float = 60.0,
    ) -> None:
        self._target = target
        self._timeout = timeout
        self._loop = asyncio.new_event_loop()
        self._queue: asyncio.Queue[tuple[str, dict[str, Any], Future[types.CallToolResult]] | None]
        self._ready = threading.Event()
        self._failure: BaseException | None = None
        self._remote: list[types.Tool] = []
        self._thread = threading.Thread(target=self._run, name="mcp-client", daemon=True)
        self._thread.start()
        if not self._ready.wait(timeout):
            raise RuntimeError("MCP connection timed out")
        if self._failure is not None:
            raise RuntimeError(f"MCP connection failed: {self._failure!r}") from self._failure
        self._check_remote_matches_local()

    @classmethod
    def stdio(cls, case_id: str, *, timeout: float = 60.0) -> McpToolLayer:
        """Start `scripts/mcp_server.py --case <id>` as a subprocess and connect to it."""
        params = mcp.StdioServerParameters(
            command=sys.executable,
            args=[str(REPO_ROOT / "scripts" / "mcp_server.py"), "--case", case_id],
            cwd=REPO_ROOT,
        )
        return cls(params, timeout=timeout)

    # ---- the ToolLayer protocol

    def specs(self) -> list[ToolSpec]:
        return list(SPECS)

    def call(self, name: str, arguments: dict[str, Any]) -> ToolResult:
        done: Future[types.CallToolResult] = Future()
        self._loop.call_soon_threadsafe(self._queue.put_nowait, (name, arguments, done))
        reply = done.result(self._timeout)
        if reply.structured_content is None:
            return ToolResult(ok=False, error="mcp_protocol_error")
        return ToolResult.model_validate(reply.structured_content)

    def close(self) -> None:
        if self._thread.is_alive():
            self._loop.call_soon_threadsafe(self._queue.put_nowait, None)
            self._thread.join(self._timeout)

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.close()

    # ---- internals

    def _check_remote_matches_local(self) -> None:
        remote = {t.name: (t.description, t.input_schema) for t in self._remote}
        local = {s.name: (s.description, s.model.model_json_schema()) for s in SPECS}
        if remote != local:
            self.close()
            raise RuntimeError("MCP tool list does not match the local tool specs")

    def _run(self) -> None:
        asyncio.set_event_loop(self._loop)
        try:
            self._loop.run_until_complete(self._main())
        except BaseException as exc:
            self._failure = exc
        finally:
            self._ready.set()
            self._loop.close()

    async def _main(self) -> None:
        self._queue = asyncio.Queue()
        async with mcp.Client(self._target) as client:
            self._remote = list((await client.list_tools()).tools)
            self._ready.set()
            while (item := await self._queue.get()) is not None:
                name, arguments, done = item
                try:
                    done.set_result(await client.call_tool(name, arguments))
                except BaseException as exc:
                    done.set_exception(exc)

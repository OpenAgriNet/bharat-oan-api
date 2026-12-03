"""Copy every chat turn that called a v1 tool to a second Langfuse project (bharat-oan-api-v1-tools).

The main project keeps receiving every trace, unchanged. This adds a second exporter
on the same OpenTelemetry pipeline: it holds each trace's spans until the trace's root
span ends, then sends the whole trace to the v1 tools project if any span in it was a
v1 tool call: a tool loaded from agents/tools/, not agents/tools/v2/ (the Beckn network
tools). Turns that only used v2 tools, or no tool, never reach that project.

A second Langfuse SDK client is not used on purpose: once two exist, every
get_client() call without a key returns a disabled client and the main project
would stop receiving traces.
"""

from __future__ import annotations

import base64
import logging
import threading
from collections import defaultdict
from collections.abc import Callable, Collection

from opentelemetry import trace
from opentelemetry.context import Context
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import ReadableSpan, Span, SpanProcessor, TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

logger = logging.getLogger(__name__)

TOOL_SPAN_PREFIX = "tool:"
TOOLS_MODULE_PREFIX = "agents.tools."
V2_TOOLS_MODULE_PREFIX = "agents.tools.v2."
LANGFUSE_OTEL_TRACES_PATH = "/api/public/otel/v1/traces"


class TracesWithSelectedTools(SpanProcessor):
    """Passes on a whole trace, once its root span ends, if it holds a selected tool span."""

    def __init__(self, next_processor: SpanProcessor, is_selected_tool: Callable[[str], bool]) -> None:
        self.next_processor = next_processor
        self.is_selected_tool = is_selected_tool
        # ponytail: spans are held in memory until their root ends; a root that never ends
        # leaks its trace. Fine for chat turns, which always close their root span.
        self.open_traces: dict[int, list[ReadableSpan]] = defaultdict(list)
        self.lock = threading.Lock()

    def on_start(self, span: Span, parent_context: Context | None = None) -> None:
        pass

    def on_end(self, span: ReadableSpan) -> None:
        trace_id = span.context.trace_id
        with self.lock:
            self.open_traces[trace_id].append(span)
            if span.parent is not None:
                return
            finished = self.open_traces.pop(trace_id)
        if any(self._is_selected_tool_span(member) for member in finished):
            for member in finished:
                self.next_processor.on_end(member)

    def _is_selected_tool_span(self, span: ReadableSpan) -> bool:
        return span.name.startswith(TOOL_SPAN_PREFIX) and self.is_selected_tool(
            span.name.removeprefix(TOOL_SPAN_PREFIX)
        )

    def shutdown(self) -> None:
        self.next_processor.shutdown()

    def force_flush(self, timeout_millis: int = 30000) -> bool:
        return self.next_processor.force_flush(timeout_millis)


def v1_tool_names(tools: Collection) -> frozenset[str]:
    """Names of the registered v1 tools: loaded from agents/tools/ itself, not agents/tools/v2/."""
    return frozenset(
        tool.function.__name__
        for tool in tools
        if tool.function.__module__.startswith(TOOLS_MODULE_PREFIX)
        and not tool.function.__module__.startswith(V2_TOOLS_MODULE_PREFIX)
    )


def langfuse_project_exporter(host: str, public_key: str, secret_key: str) -> OTLPSpanExporter:
    """An OTLP exporter that writes to one Langfuse project, chosen by its key pair."""
    credentials = base64.b64encode(f"{public_key}:{secret_key}".encode()).decode()
    return OTLPSpanExporter(
        endpoint=host.rstrip("/") + LANGFUSE_OTEL_TRACES_PATH,
        headers={"Authorization": f"Basic {credentials}"},
    )


def start_v1_tools_project(
    host: str | None,
    public_key: str | None,
    secret_key: str | None,
    tools: Collection,
) -> bool:
    """Attach the v1-tools exporter to the global tracer provider. Off unless all three are set."""
    if not (host and public_key and secret_key):
        return False
    provider = trace.get_tracer_provider()
    if not isinstance(provider, TracerProvider):
        logger.warning("No OpenTelemetry SDK tracer provider; v1 tool traces are not copied")
        return False
    names = v1_tool_names(tools)
    provider.add_span_processor(
        TracesWithSelectedTools(
            BatchSpanProcessor(langfuse_project_exporter(host, public_key, secret_key)),
            names.__contains__,
        )
    )
    logger.info("Copying traces that call these %d v1 tools to the v1 tools Langfuse project: %s",
                len(names), sorted(names))
    return True

from types import SimpleNamespace

from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from helpers.langfuse_v1_tools_project import (
    TracesWithSelectedTools,
    start_v1_tools_project,
    v1_tool_names,
)


def _tool(name, module):
    function = lambda: None
    function.__name__ = name
    function.__module__ = module
    return SimpleNamespace(function=function)


def _tracer_exporting_v1_tool_traces(v1_tools):
    exported = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(TracesWithSelectedTools(SimpleSpanProcessor(exported), v1_tools.__contains__))
    return provider.get_tracer("test"), exported


def test_v1_tool_names_registered_tools_skips_v2_modules():
    tools = [
        _tool("get_mandi_prices", "agents.tools.v2.mandi"),
        _tool("get_weather_forecast", "agents.tools.weather"),
        _tool("search_documents", "agents.tools.search"),
    ]

    assert v1_tool_names(tools) == {"get_weather_forecast", "search_documents"}


def test_traces_with_selected_tools_v1_tool_call_exports_whole_trace():
    tracer, exported = _tracer_exporting_v1_tool_traces({"get_weather_forecast"})

    with tracer.start_as_current_span("chat"):
        with tracer.start_as_current_span("moderation"):
            pass
        with tracer.start_as_current_span("tool:get_weather_forecast"):
            pass

    assert sorted(span.name for span in exported.get_finished_spans()) == [
        "chat",
        "moderation",
        "tool:get_weather_forecast",
    ]


def test_traces_with_selected_tools_only_v2_or_no_tools_exports_nothing():
    tracer, exported = _tracer_exporting_v1_tool_traces({"get_weather_forecast"})

    with tracer.start_as_current_span("chat"), tracer.start_as_current_span("tool:get_mandi_prices"):
        pass
    with tracer.start_as_current_span("chat"):
        pass

    assert exported.get_finished_spans() == ()


def test_start_v1_tools_project_missing_keys_stays_off():
    assert start_v1_tools_project("https://langfuse.example", "pk", None, tools=[]) is False
    assert start_v1_tools_project(None, "pk", "sk", tools=[]) is False

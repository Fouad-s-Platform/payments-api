import logging

from fastapi import FastAPI
from fastapi.testclient import TestClient
from opentelemetry.trace import SpanKind
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import (
    InMemorySpanExporter,
)

from app.tracing import configure_tracing, instrument_http_tracing


def test_tracing_disabled_without_endpoint(monkeypatch):
    monkeypatch.delenv(
        "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT",
        raising=False,
    )

    app = FastAPI()

    assert configure_tracing(
        app, "payments-api", "0.5.0", "test"
    ) is None


def test_http_tracing_and_log_correlation(caplog):
    exporter = InMemorySpanExporter()
    provider = TracerProvider(shutdown_on_exit=False)
    provider.add_span_processor(SimpleSpanProcessor(exporter))

    app = FastAPI()

    @app.get("/api")
    def api():
        return {"status": "ok"}

    @app.get("/healthz")
    def health():
        return {"status": "healthy"}

    @app.get("/readyz")
    def readiness():
        return {"status": "ready"}

    instrument_http_tracing(app, provider)

    try:
        with caplog.at_level(logging.INFO, logger="uvicorn.error"):
            with TestClient(app) as client:
                assert client.get("/api").status_code == 200
                assert client.get("/healthz").status_code == 200
                assert client.get("/readyz").status_code == 200

        spans = exporter.get_finished_spans()

        assert len(spans) == 1

        span = spans[0]
        assert span.kind == SpanKind.SERVER
        assert span.name == "GET /api"

        assert f"trace_id={span.context.trace_id:032x}" in caplog.text
        assert f"span_id={span.context.span_id:016x}" in caplog.text

    finally:
        provider.shutdown()

import logging
import os

from fastapi import FastAPI, Request
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor


logger = logging.getLogger("uvicorn.error")

EXCLUDED_URLS = r"/(?:healthz|readyz|metrics)/?(?:\?.*)?$"


async def record_trace_context(request: Request, call_next):
    context = trace.get_current_span().get_span_context()
    status = 500

    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        if context.is_valid and context.trace_flags.sampled:
            route = getattr(
                request.scope.get("route"),
                "path",
                "unmatched",
            )

            logger.info(
                "request_completed method=%s route=%s status=%d "
                "trace_id=%032x span_id=%016x",
                request.method,
                route,
                status,
                context.trace_id,
                context.span_id,
            )


def instrument_http_tracing(
    app: FastAPI,
    provider: TracerProvider,
) -> None:
    app.middleware("http")(record_trace_context)

    FastAPIInstrumentor.instrument_app(
        app,
        tracer_provider=provider,
        excluded_urls=EXCLUDED_URLS,
        exclude_spans=["receive", "send"],
    )


def configure_tracing(
    app: FastAPI,
    service_name: str,
    service_version: str,
    environment: str,
) -> TracerProvider | None:
    endpoint = os.getenv(
        "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT", ""
    ).strip()

    if not endpoint:
        return None

    resource = Resource.create({
        "service.name": service_name,
        "service.version": service_version,
        "deployment.environment.name": environment,
    })

    provider = TracerProvider(
        resource=resource,
        shutdown_on_exit=False,
    )

    exporter = OTLPSpanExporter(
        endpoint=endpoint,
        timeout=5,
    )

    provider.add_span_processor(
        BatchSpanProcessor(
            exporter,
            max_queue_size=512,
            max_export_batch_size=128,
            schedule_delay_millis=1000,
        )
    )

    instrument_http_tracing(app, provider)

    return provider

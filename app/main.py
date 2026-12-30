import os
from contextlib import asynccontextmanager
from html import escape
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from app.metrics import metrics_lifespan, record_http_metrics
from app.tracing import configure_tracing

SERVICE_NAME = "payments-api"
VERSION = "0.5.0"
ENVIRONMENT = os.getenv("APP_ENV", "local")

TEMPLATE_PATH = Path(__file__).parent / "templates" / "index.html"
HTML_TEMPLATE = TEMPLATE_PATH.read_text(encoding="utf-8")

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        async with metrics_lifespan(app):
            yield
    finally:
        provider = getattr(app.state, "tracer_provider", None)
        if provider is not None:
            provider.shutdown()


app = FastAPI(
    title="Payments API",
    version=VERSION,
    lifespan=lifespan,
)


app.middleware("http")(record_http_metrics)


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def root():
    return (
        HTML_TEMPLATE
        .replace("{{VERSION}}", escape(VERSION))
        .replace("{{ENVIRONMENT}}", escape(ENVIRONMENT.upper()))
    )


@app.get("/api")
def service_info():
    return {
        "service": SERVICE_NAME,
        "version": VERSION,
        "environment": ENVIRONMENT,
    }


@app.get("/healthz")
def health():
    return {"status": "healthy"}


@app.get("/readyz")
def readiness():
    return {"status": "ready"}


@app.get("/api/release")
def release_info():
    return {
        "service": SERVICE_NAME,
        "version": VERSION,
        "environment": ENVIRONMENT,
        "release": "progressive-delivery",
    }

app.state.tracer_provider = configure_tracing(
    app,
    service_name=SERVICE_NAME,
    service_version=VERSION,
    environment=ENVIRONMENT,
)

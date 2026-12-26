import os
from contextlib import asynccontextmanager
from time import perf_counter

from fastapi import FastAPI, Request
from prometheus_client import Counter, Histogram, start_http_server


HTTP_REQUESTS = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "route", "status"],
)

HTTP_REQUEST_DURATION = Histogram(
    "http_request_duration_seconds",
    "HTTP request processing duration in seconds",
    ["method", "route"],
)

EXCLUDED_PATHS = {"/healthz", "/readyz"}

HTTP_METHODS = {
    "GET", "POST", "PUT", "PATCH",
    "DELETE", "HEAD", "OPTIONS",
}


@asynccontextmanager
async def metrics_lifespan(app: FastAPI):
    host = os.getenv("METRICS_HOST", "0.0.0.0")
    port = int(os.getenv("METRICS_PORT", "9091"))

    server, thread = start_http_server(port, addr=host)

    try:
        yield
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


async def record_http_metrics(request: Request, call_next):
    if request.url.path in EXCLUDED_PATHS:
        return await call_next(request)

    start = perf_counter()
    status = 500

    method = request.method
    if method not in HTTP_METHODS:
        method = "OTHER"

    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        route = getattr(
            request.scope.get("route"),
            "path",
            "unmatched",
        )

        HTTP_REQUESTS.labels(
            method=method,
            route=route,
            status=str(status),
        ).inc()

        HTTP_REQUEST_DURATION.labels(
            method=method,
            route=route,
        ).observe(perf_counter() - start)

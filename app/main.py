from fastapi import FastAPI

app = FastAPI(
    title="Payments API",
    version="0.1.0",
)


@app.get("/")
def root():
    return {"service": "payments-api", "version": "0.1.0"}


@app.get("/healthz")
def health():
    return {"status": "healthy"}


@app.get("/readyz")
def readiness():
    return {"status": "ready"}

# Payments API

Reference Python application for Fouad's Platform.

## Overview

Payments API demonstrates how application developers
consume standardized delivery, security and operational
capabilities provided by the Internal Developer Platform.

## Endpoints

| Endpoint | Purpose |
|----------|---------|
| `/` | Service information |
| `/healthz` | Liveness |
| `/readyz` | Readiness |

## Technology Stack

- Python 3.13
- FastAPI
- Uvicorn
- Pytest

## Platform Integration

The application is designed to consume the platform's
secure Python CI golden path:

1. Source retrieval
2. Automated application testing
3. Rootless container image building
4. Vulnerability scanning
5. CycloneDX SBOM generation
6. Immutable image publication
7. KMS-backed image signing and SBOM attestation

## Security

- Non-root container execution
- Unprivileged application port
- Runtime and development dependency separation
- No embedded credentials or secrets

## Scope

This is a reference service for platform engineering
and security validation. It does not process real payments.

## Continuous Integration

Changes pushed to the main branch automatically trigger
the platform-managed secure CI pipeline through authenticated
GitHub webhooks.

# Payments API

Reference Python application for **Fouad's Platform** — an
enterprise-inspired Internal Developer Platform built on AWS
and Kubernetes.

**Build. Deploy. Operate. Secure.**

## Overview

Payments API demonstrates how application developers consume
standardized delivery, security and operational capabilities
provided by the platform without managing the underlying
infrastructure or deployment pipeline.

## Development Environment

**Public endpoint:** https://payment.fouadyasin.me

The application provides a lightweight web interface displaying
the service version, deployment environment and available endpoints.

## Endpoints

| Endpoint | Purpose |
|----------|---------|
| / | Application web interface |
| /api | Service metadata, version and environment |
| /healthz | Liveness |
| /readyz | Readiness |
| /docs | Interactive OpenAPI documentation |

## Technology Stack

- Python 3.13
- FastAPI
- Uvicorn
- Pytest
- HTML and CSS

## Platform Integration

The application consumes the platform-managed secure Python
delivery golden path:

1. Source retrieval
2. Automated application testing
3. Rootless container image building
4. Vulnerability scanning
5. CycloneDX SBOM generation
6. Immutable image publication to Amazon ECR
7. AWS KMS-backed image signing and SBOM attestation
8. Automated GitOps promotion pull request

## Continuous Delivery

Changes pushed to the main branch automatically trigger
the Tekton pipeline through authenticated GitHub webhooks.

Following successful CI and security validation, the platform
creates a promotion pull request in the platform-gitops repository.

Deployment is initiated by Argo CD after the promotion pull
request is reviewed and merged.

## Security

- Non-root container execution
- Read-only container root filesystem
- Dropped Linux capabilities
- Disabled privilege escalation
- Immutable image references
- KMS-backed image signing
- Namespace-level network isolation
- Restricted Gateway ingress
- Public HTTPS through AWS ACM
- No embedded credentials or secrets

## Scope

This application is a reference workload for platform engineering
and security validation. It does not process real payments.

## Platform Repositories

- [Infrastructure](https://github.com/Fouad-s-Platform/platform-infrastructure)
- [Kubernetes Foundation](https://github.com/Fouad-s-Platform/platform-kubernetes)
- [GitOps and Delivery](https://github.com/Fouad-s-Platform/platform-gitops)

---

**Fouad's Platform — Build. Deploy. Operate. Secure.**

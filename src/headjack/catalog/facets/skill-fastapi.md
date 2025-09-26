---
id: skill-fastapi
version: 1.0.0
title: FastAPI API Service Practices
tags: [python, api, fastapi]
provides: [http-api]
requires: [python-standards]
conflicts: []
license: MIT
inputs: {}
---

Build FastAPI services with security, clarity, and observability.

- Strict CORS: explicit allowlist; no `*`; avoid credentials unless needed.
- Validate models with Pydantic; document with OpenAPI; enforce response models.
- Security headers: set a strong default CSP at the ingress; HTTPS only.
- Auth: JWT or OIDC; verify `iss`, `exp`, `nbf`, and `aud` claims precisely.
- Logging: JSON to stdout; redact Authorization and Cookie headers.
- Metrics/Tracing: instrument with OpenTelemetry; emit OTLP to collector.
- Deploy: pin container and chart versions; never use `latest`.

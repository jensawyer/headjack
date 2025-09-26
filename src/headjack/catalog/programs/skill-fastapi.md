---
id: skill-fastapi
version: 1.0.0
title: FastAPI API Service Practices (Deprecated)
tags: [python, api, fastapi]
provides: [http-api]
requires: [python-standards]
conflicts: []
license: MIT
inputs: {}
---

Note: This program is superseded by more focused items. Prefer composing:

- `skill-fastapi-core@1.0.0` for FastAPI framework practices
- `security-cors-strict@1.0.0` for CORS policy
- `security-auth-oidc-jwt@1.0.0` for OIDC/JWT verification
- `security-headers@1.0.0` for security headers
- `observability-otel@1.0.0` and `logging-json-redaction@1.0.0` for telemetry/logging

The content below remains for historical context and will be removed in a future version.

Build FastAPI services with security, clarity, and observability.

- Strict CORS: explicit allowlist; no `*`; avoid credentials unless needed.
- Validate models with Pydantic; document with OpenAPI; enforce response models.
- Security headers: set a strong default CSP at the ingress; HTTPS only.
- Auth: JWT or OIDC; verify `iss`, `exp`, `nbf`, and `aud` claims precisely.
- Logging: JSON to stdout; redact Authorization and Cookie headers.
- Metrics/Tracing: instrument with OpenTelemetry; emit OTLP to collector.
- Deploy: pin container and chart versions; never use `latest`.

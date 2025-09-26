---
id: logging-json-redaction
version: 1.0.0
title: Logging — JSON + Redaction
tags: [logging, security]
license: MIT
inputs: {}
---

Emit structured JSON logs to stdout with redaction.

- Log in JSON; include stable fields and severity; avoid high-cardinality clutter.
- Redact secrets (Authorization, Cookie, tokens, passwords); avoid PII.
- Include `trace_id`/`span_id` in logs; bind request IDs for correlation.
- Prefer server-side sampling; keep production logs concise and actionable.

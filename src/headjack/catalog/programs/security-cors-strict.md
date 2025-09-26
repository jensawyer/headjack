---
id: security-cors-strict
version: 1.0.0
title: CORS — Strict Defaults
tags: [security, cors, web]
license: MIT
inputs: {}
---

Apply a strict, explicit CORS policy.

- Use an allowlist of known origins; do not use `*`.
- Avoid credentials unless strictly required; prefer token-based auth.
- Set `Vary: Origin` when origin-dependent responses are possible.
- Cache preflight responses conservatively; avoid stale, permissive cache.
- Prefer enforcing CORS at ingress (reverse proxy) over app code.
- In dev, keep origins scoped to `http(s)://localhost:PORT` only.

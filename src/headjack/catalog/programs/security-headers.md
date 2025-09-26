---
id: security-headers
version: 1.0.0
title: Security Headers — Strong Defaults
tags: [security, headers]
license: MIT
inputs: {}
---

Set strong, explicit security headers (preferably at ingress).

- CSP: default-src 'none'; script/style from trusted sources only; avoid inline.
- HSTS: enable with a long max-age; include subdomains in production.
- Referrer-Policy: `strict-origin-when-cross-origin`.
- X-Content-Type-Options: `nosniff`.
- X-Frame-Options: `DENY` (or CSP `frame-ancestors`).
- Expect-CT: deprecated, but ensure TLS is modern and consistent.

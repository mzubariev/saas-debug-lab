---
name: security-review
description: Security review of a diff. Use when it touches auth, JWT, passwords, nginx, secrets, env files, CI permissions, dependencies, webhooks, logging, or LLM input.
---
# Security review
Report only findings with file, line, impact and fix. Do not edit.
- Secrets or tokens in code, logs, test reports, artifacts.
- Auth: missing checks, trusted headers, token validation.
- Input: size limits, injection (SQL, shell, template), SSRF in outbound URLs.
- nginx: limit keys (an empty key is not limited), newly exposed routes.
- CI: permissions, untrusted input in `run`, unpinned actions.
- Dependencies: need, maintenance, pinned lock.
- LLM: untrusted text kept apart from instructions, output validated, no automatic destructive action.
Known deferred issues are in KNOWN_ISSUES.md: do not report them as new.

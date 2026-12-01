# Security Policy

## Built-In Defenses in `no-yapping-agent`

This repository ships defensive guardrails designed to catch accidental secret exposure and unsafe agent behavior before code reaches a remote repository:

1. **Global `pre-commit` Secret & Artifact Shield** ([00-AgentOS/hooks/pre-commit](./00-AgentOS/hooks/pre-commit)):
   - Blocks staged `.env` files, private keys (`*.pem`, `*.key`, `id_rsa`, `id_ed25519`), credential JSON files outside `tests/fixtures/`, data/model artifacts, and files larger than `500KB`.
   - Scans staged diffs for common API key, token, database credential URL, and private key header patterns.
2. **Fail-Open Turn Reminder Hook** ([00-AgentOS/hooks/handoff_reminder.py](./00-AgentOS/hooks/handoff_reminder.py)):
   - Runs strictly locally on `transcriptPath` with read-only access and returns `{}` on any parse/IO error without sending user transcript data to the model or external endpoints.
3. **Prompt Injection Isolation** ([AGENTS.md](./AGENTS.md)):
   - External web content is explicitly treated as untrusted passive data.

## Reporting a Vulnerability

If you discover a bypass in the `pre-commit` hook patterns, symlink/junction handling, or governance audit script:

- **Do not** publish live exploit payloads or secret material in a public issue.
- Open a private **GitHub Security Advisory** under the repository's **Security** tab (`Advisories -> Report a vulnerability`), or provide a sanitized minimal reproduction with synthetic placeholder text (such as `<REDACTED_TOKEN>`).
- Confirmed hook bypasses and safety fixes are prioritized and covered by regression tests in [tests/test_git_hooks.py](./tests/test_git_hooks.py) and [tests/test_handoff_hook.py](./tests/test_handoff_hook.py).

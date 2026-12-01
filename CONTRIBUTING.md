# Contributing to `no-yapping-agent`

Contributions are welcome — especially cross-platform improvements, English translations/localizations of bundled skills and playbooks, new hook test cases, and tighter anti-slop guardrails.

## Before Opening a Pull Request

1. **Fork & branch** from `main` using a descriptive branch name (`feat/...`, `fix/...`, `docs/...`, `ci/...`).
2. **Respect governance limits**:
   - Root [AGENTS.md](./AGENTS.md) must stay `<= 50` lines and `<= 4,500` characters.
   - Architecture playbooks under [02-Areas/Software-Architecture/](./02-Areas/Software-Architecture/README.md) must stay `<= 100` lines, include valid frontmatter (`type: playbook`), and be indexed in `02-Areas/Software-Architecture/README.md`.
   - If you add or rename a skill in `00-AgentOS/skills/<name>/SKILL.md`, keep its frontmatter `name` matched and update the skills table + `(N Active Skills)` count in [README.md](./README.md).
   - Keep pure LF (`\n`) line endings in `setup.sh` and `00-AgentOS/hooks/*`.
3. **Run all local checks** (all must exit `0`):
   ```bash
   ruff check scripts/ tests/ 00-AgentOS/hooks/handoff_reminder.py
   bash -n setup.sh 00-AgentOS/hooks/pre-commit 00-AgentOS/hooks/commit-msg
   python scripts/audit_vault.py
   pytest -v
   ```
4. **Commit message format**: Follow Conventional Commits (`<type>(<scope>): <subject>`), enforced by [00-AgentOS/hooks/commit-msg](./00-AgentOS/hooks/commit-msg).
   - Allowed types: `feat`, `fix`, `docs`, `refactor`, `chore`, `test`, `ci`, `build`, `perf`, `style`, `revert`.

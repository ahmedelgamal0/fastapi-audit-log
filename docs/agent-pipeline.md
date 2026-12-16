# Agent pipeline

Issues can be implemented by a Claude agent, and every pull request gets an automated review. Humans still decide what merges and what gets released.

```text
 Issue ──label agent:implement──▶ Implementer agent ──▶ PR (claude/… branch, "Closes #N")
                                                         │
                     ┌───────────────────────────────────┼─────────────────────────┐
                     ▼                                   ▼                         ▼
                 CI (lint, mypy, docs,            Reviewer agent            You: "@claude …"
                 pytest 3.11–3.13)                (inline + verdict)        on the PR → implementer
                     │ fails on claude/*                                    revises the branch
                     ▼
                 CI fixer agent (≤3 attempts, then label needs-human)
                                                         │
                                        You review & merge ▼
                         tag vX.Y.Z ──▶ Publish: CI → build → PyPI + GitHub Release
```

| Stage | Workflow | Trigger | Can push code? |
|---|---|---|---|
| Implement | `claude.yml` | label `agent:implement` on an issue, or `@claude` in a comment | yes, to `claude/*` branches |
| Test | `ci.yml` | every PR and every push to `main` | no |
| Fix CI | `claude-ci-fix.yml` | CI failed on a `claude/*` PR | yes, to that branch, at most 3 times |
| Review | `claude-review.yml` | PR opened or updated (not drafts) | no, comments only |
| Merge | **you** | | |
| Docs | `docs.yml` | push to `main` touching docs or code | no; deploys GitHub Pages |
| Release | `publish.yml` | tag `v*.*.*` | no; PyPI and a GitHub Release |

The agents follow [`CLAUDE.md`](https://github.com/ahmedelgamal0/fastapi-audit-log/blob/main/CLAUDE.md) in the repository root.

## Day-to-day

1. Open an issue with the **Feature / task** template and give it clear acceptance criteria.
2. Add the `agent:implement` label. A progress comment appears on the issue, then a PR.
3. Wait for CI and the reviewer's verdict. To ask for changes, comment `@claude please …` on the PR.
4. Merge when you're happy. Nothing is published to PyPI until you push a release tag; see [Releasing](contributing.md#releasing).

## One-time setup

1. **Claude GitHub App and token:** in Claude Code, inside this repository, run `/install-github-app`. It installs the app and stores `CLAUDE_CODE_OAUTH_TOKEN`, or `ANTHROPIC_API_KEY` if you choose API billing, as a repository secret. The workflows accept either one. Until one exists, the agent workflows show as **skipped**, not failed.
2. **Labels:** `agent:implement` and `needs-human` (already created).
3. **Branch protection (recommended):** require pull requests and passing CI on `main`. Without it, the "only humans merge" rule is enforced only by the agents' tool permissions and `CLAUDE.md`, not by GitHub.

## Safety

- The implementer refuses to run on pull requests from forks: it runs with write access and secrets.
- Fork pull requests get no secrets, so the reviewer is skipped for them.
- No agent may merge, tag, push to `main` or edit `.github/workflows/`. The agents' tool permissions block merging, tagging and pushing to `main`; `CLAUDE.md` covers the workflow rule.

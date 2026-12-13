# AGENTS.md — ENG01 Project Instructions

## 1. Core Principles (Constitution Sync)
- **Single Source of Truth:** Strictly follow `.specify/memory/constitution.md`, approved specifications, and existing architecture boundaries.
- **Minimal-Diff Only:** Edit only the exact lines/functions required. Never rewrite entire files or refactor unrelated code.
- **Scope Control:** Implement only the explicitly requested task and its necessary dependencies. Do not independently expand scope, change public interfaces, database schemas, or module responsibilities.
- **Dependency & Secret Guard:** Never install/upgrade packages (`pip`/`npm`) without explicit approval. Never expose secrets or unnecessarily inspect `.env` and secret files.
- **Git Safety:** Never run destructive commands (`git reset --hard`, `git push --force`, `rm -rf`, DB drops) without explicit confirmation.
- **Context Hygiene:** Never perform broad scans of generated, dependency, or Git internals (`.venv/`, `node_modules/`, `dist/`, `.next/`, `.git/`). Access lockfiles or generated files only when directly relevant to the task.

## 2. Project Structure & Navigation
- **Backend:** Python (`.venv` active environment) — respect existing service/router/repository layers.
- **Frontend:** TypeScript — match existing component, state, and styling conventions.
- **Specs:** Active feature docs live in `specs/` (managed via Spec-Kit).

## 3. Execution, Verification & Anti-Loop Rules
- **Feature Workflow:** Inspect the current branch, working tree, and relevant implementation before making changes. Follow `specs/<feature>/spec.md` -> `plan.md` -> `tasks.md`. Mark tasks `[X]` only after implementation and required verification.
- **Small Fixes:** Jump directly to target file, apply minimal patch, and verify immediately.
- **Verification Commands:** Run the smallest relevant verification first. Expand to integration tests, architecture guards, and frontend checks only when affected by the change or required by project policy. Never claim verification that was not actually performed.
  Run from the repository root:
  - Python tests without DB: `.venv/Scripts/python.exe -m pytest -q -m "not integration"`; target a specific test file/function for a small fix.
  - Architecture guard (required for Python behavior changes): `.venv/Scripts/python.exe -m eng01.architecture_check`.
  - Frontend typecheck: `npm.cmd --prefix frontend run check`; frontend build: `npm.cmd --prefix frontend run build`.
  - Full verification including PostgreSQL integration tests: `powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/dev.ps1 check -DatabaseTests`. Requires ENG01 PostgreSQL ready; fixtures create/drop a temporary DB, subject to the explicit-confirmation rule above.
  - Documentation-only changes: verify content, referenced paths, and diff; application tests/build are unnecessary unless affected.
- **Anti-Loop Stop Rule:** If the same fix fails verification twice without new diagnostic evidence, stop and report the blocker. Do not repeat identical attempts blindly. A materially different approach is allowed when supported by new evidence.
- **Change Tracking & Review Gate:** Maintain a running log of every modified file, symbol/function, and behavioral impact during the session. When the user requests code approval or final review, re-inspect the full `git diff` against the requested scope, constitution, and verification results before confirming readiness.

## 4. On-Demand Skill Routing (Load Only When Needed)
- **Skill Locations:** All ten routed skill names match their `SKILL.md` metadata under `~/.agents/skills/` on this machine; they are not installed under `~/.codex/skills/` or the repo's `.codex/skills/`.
- **Bugs / Failures:** `$systematic-debugging` + `$verification-before-completion`
- **Backend / DB:** `$async-python-patterns`, `$api-design-principles`, `$postgresql-table-design`
- **Frontend / UI:** `$vercel-react-best-practices`, `$frontend-design`, `$web-design-guidelines`
- **Cleanup / Review:** `$ai-debt-detector` + `$requesting-code-review`
- Load only the skills relevant to the current task.

## 5. Output Discipline (Token Saver)
- Report concisely: modified files, summary of changes in <= 3 bullets, and verification results.
- On build/test failure, inspect the relevant error output and traceback sections first. Expand investigation only when necessary to identify the root cause.
- Clearly distinguish completed work, unverified work, and blockers.
- Include a compact `Change Ledger` (`file -> symbol -> reason`) at the end of implementation reports.

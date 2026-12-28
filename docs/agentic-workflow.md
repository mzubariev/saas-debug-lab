# Agentic workflow for saas-debug-lab (whole repository)

Grok Build CLI first, Claude Code compatible.

## 1. Target

| Layer | Where | Rule |
|---|---|---|
| Map | `AGENTS.md`, about 100 lines | pointers and hard invariants only |
| Knowledge | `docs/`, existing service docs | one fact, one home |
| Procedures | `.claude/skills/<name>/SKILL.md` | how to do a kind of work; links to docs |
| Work items | `docs/specs/active/`, `docs/specs/done/` | one spec per task |
| Decisions | `docs/decisions/` (ADRs), `testing/KNOWN_ISSUES.md` | why it is so |
| Checks | root `make check` | the only definition of "clean" |
| Automation | hooks, git hooks, CI | call `make` targets, never their own commands |
| Review | `.claude/agents/reviewer.md` | fresh context, read-only |

Areas: services, workers, shared, infra, frontend, testing, load-tests, chaos, later rag.

## 2. Where agent knowledge comes from

1. General language and framework knowledge: the model. Do not write textbooks.
2. Version-specific library APIs: Context7, with the version from the lock file.
3. Our architecture and conventions: `docs/architecture/`, `docs/conventions/<area>.md`
(only rules that differ from common practice or were violated before).
4. Anything a tool can check: a linter or structural test, not prose.

## 3. Task cycle (lightweight spec-driven development)

1. `write-spec`: the agent interviews the human (grilling) and writes the spec. Human approves.
2. New session, `implement-task`: verify, plan (human approves), code.
3. `make check` and the spec's tests until green.
4. `reviewer` subagent, at most 2 fix rounds.
5. Human reads the diff, approves commit and PR.
6. A repeated mistake becomes a check, else one line in a skill or convention.

Small change (one sentence describes it): skip the spec. Large feature (RAG): design doc,
then one spec per task.

## 4. Checks

| Target | Tool (confirm in step 1 what already exists) |
|---|---|
| Python format, lint, types | ruff, pyright: all areas |
| Architecture boundaries | import-linter or structural tests |
| Duplication | jscpd |
| JS/TS (k6, frontend) | eslint or biome, tsc for frontend |
| Bash (chaos) | shellcheck, shfmt |
| Compose, Dockerfiles, workflows | `docker compose config -q`, Trivy (exists), actionlint |
| Secrets, dependencies | gitleaks, pip-audit (exist), npm audit (exists) |

New checks on old code: measure, then gate at the current level (baseline or changed files)
and only tighten.

## 5. Build steps (each: spec, implement, review, commit)

- [x] **S1. Inventory (read-only).** Prompt: "Read the whole repository structure, Makefiles,
  pyproject files, CI, hooks and docs. Write results to docs/local/audit/agent-workflow-v1/.
- [ ] **S2. One entry point.** `make check` and `make check-fast`, reusing existing targets.
  Done when: every area has a check or a written reason, and each check is shown to fail.
- [ ] **S3. Map and knowledge.** `AGENTS.md` for the whole repo, `docs/conventions/<area>.md`
  from the old rules in git history. Done when: a new session answers "how do I add a test,
  an endpoint, a chaos scenario" from these files.
- [ ] **S4. Skills and reviewer.** `write-spec`, `implement-task`, `review-diff`,
  `security-review`, plus one skill per area only where S1 shows real rules.
- [ ] **S5. Hooks.** After edit: `make check-fast`. Commit message hook. Verify in Grok Build
  and Claude Code, including folder trust.
- [ ] **S6. CI.** CI calls the same targets; `ci-gate` needs them.
- [ ] **S7. Pilot** on T1 (producer event snapshots). Record metrics.
- [ ] **S8. Ratchet**, one check per task.
- [ ] **S9. Later:** extract a language-neutral template repository.

## 6. Metrics (per task)

Time, review rounds, caught by checks, caught by reviewer, fixed by human.

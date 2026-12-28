# T1: producer event snapshot tests must run in CI [VERIFY FIRST]

## Problem
`test_produced_*` are collected only with `--service <producer>`. In `ci.yml`, job
`component-contract`, the events step has no `--service` and runs only for task-service.

## Step 1: verify, then stop and report
`make deps-up`, then in `testing/`:
1. `uv run pytest tests/contract/events --collect-only -q`
2. `uv sync --group task-service`, same command with `--service task-service`
3. `uv sync --group webhook-receiver`, same command with `--service webhook-receiver`
4. Check the last CI log: which `test_produced_*` actually ran?

## Step 2: plan (approved by the human before any edit)
Expected shape, one step in `ci.yml`:
- runs for task-service and webhook-receiver, passes `--service ${{ matrix.service }}`;
- keeps `!cancelled()`;
- service-agnostic tests run once: webhook-receiver adds `-k test_produced`;
- JUnit `junit-events-<service>.xml`; update upload-artifact and test-reporter (unique name).

## Done when
- A draft PR run shows all three `test_produced_*` executed and passing; `ci-gate` is green.
- `make t-lint` passes.

## Docs
`KIT_MAP.md` (P4.1, P5), `testing/README.md` (CI). `KNOWN_ISSUES.md` only for a new defect.
Russian docs (in Russian, only if they describe this): `STUDY_2_TESTING_CHEATSHEET.md`,
`saas-debug-lab-test-map.md` in `testing/docs/local/`.

## Commit
`chore(ci): [T1] run producer event snapshot tests for each producer`

## Review (new session, a different model)
"Review the diff against this spec and AGENTS.md. Do not edit. Report only: unmet criteria,
duplication, anything outside scope, checks that could pass while testing nothing."

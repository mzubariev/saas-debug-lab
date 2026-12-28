---
name: implement-task
description: Run the whole implement, check, review, fix cycle for an approved spec in docs/specs/. Use when asked to implement a spec or a task.
---
# Implement a spec
1. Read the spec. Verify first if it says so. Show the plan and what you reuse; wait for approval.
2. Implement.
3. Run the spec's checks and `bash scripts/quality.sh`. Fix until green. Never silence a rule without a reason.
4. Start the `reviewer` subagent with the spec path only, not your reasoning.
5. On `VERDICT: fix`: fix or rebut each finding, then repeat steps 3 and 4.
6. Stop after 2 review rounds or 3 failed fixes and report what is open.
7. Report as in `AGENTS.md`, with the last verdict. Never commit without approval.
If you cannot start a subagent, say so and ask the human to run `review-diff` in a new session.

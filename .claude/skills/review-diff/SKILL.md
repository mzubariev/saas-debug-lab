---
name: review-diff
description: Independent review of a diff against its spec. Use when asked to review changes, a branch or a PR. Run in a new session with a different model than the author.
---
# Review (do not edit)
Read the spec, `AGENTS.md` and the diff. Report findings only, most severe first, each with file and line.
- Unmet "Done when" items, or checks claimed but not run.
- Tests that cannot fail, assert the mock, or collect nothing.
- Duplication: search the repo for existing helpers the new code repeats.
- Scope creep, needless abstractions or options: say what to delete.
- A decision now made in two places.
- Docs that became false.
- Auth, secrets, nginx, CI, dependencies or LLM input touched: also apply `security-review`.
End with: approve, or fix these first.

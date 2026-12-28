---
name: write-spec
description: Turn a backlog task or idea into a short spec in docs/specs/. Use before implementing any new task, or when asked for a spec, grilling or a plan of a task.
---
# Write a spec (change no code)
1. Read the task text, then only the code it touches. Check its claims against the code and list contradictions.
2. Grill: ask about what code cannot answer, one question at a time, with your recommended answer. Stop when the answers no longer change the design.
3. Write `docs/specs/T<nn>-<slug>.md`, 10 to 40 lines:
   - Problem and evidence
   - Verify first (commands), if the problem is not proven
   - Scope and out of scope
   - What to reuse (files, fixtures, make targets)
   - Done when (commands and observable results, including how the check can fail)
   - Docs to update, only those that describe the changed behaviour
   - Commit message
4. Too big for one commit or one session: split into several specs and say why.
5. Stop and wait for approval.

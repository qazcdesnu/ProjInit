---
name: workflow
description: Shows or changes the way of working (PR unit, question timing). Use when the user calls {{call}}workflow or asks to change the PR unit or the question timing.
---

Show or change the way-of-working settings. If the user gave values with the call, those are the values to change to.

1. Check the current values with `{{projinit}} workflow`.
2. If there are no values to change to, briefly show the current values and what each value means, and ask the user what to change to what. What the values mean is in "4.10 Deferring decisions" and "4.11 Autonomous runs" of knowledge/procedural/TaskRule.md and "6. PR unit" of knowledge/procedural/PullRequestRule.md.
3. Once the values are settled, follow "4.12 Changing the workflow" of knowledge/procedural/TaskRule.md: change them with `{{projinit}} workflow --pr-unit <value> --questions <value>` (only what changes) and commit. Do not edit projinit.toml directly.

---
name: review
description: Reviews deferred decisions (the review queue items in knowledge/prospective/ReviewQueue.md) with the user one by one. Use when the user calls {{call}}review or asks to review deferred decisions.
---

Review the gathered review queue items with the user.

1. Find the `[ ]` items in knowledge/prospective/ReviewQueue.md. If there are none, say there is nothing to review and stop.
2. Follow "4.13 Reviewing together" of knowledge/procedural/TaskRule.md. Show items one at a time, `Stopped` items first; briefly explain the task, the provisional decision (or why it stopped) and the alternatives, then let the user choose. Do not hand over a list of questions at once.
3. Write the results in the format of "6.8 Review queue" of knowledge/procedural/TaskRule.md, and register the fix as an issue for items where another option was chosen. When all are done, commit the review results and ask whether to handle the registered issues right away.

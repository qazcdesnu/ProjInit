---
name: facts
description: Adds facts, decisions and preferences to use again after a task to the facts list (knowledge/semantic/Facts.md), or replaces changed items. Use when finishing a task, when the user states a preference, or when the user calls {{call}}facts.
---

Add facts, decisions and preferences to use again to the facts list, or replace changed items. The rule is "4.15 Facts list" of knowledge/procedural/TaskRule.md, and the format is "6.11 Facts list".

1. Read knowledge/semantic/Facts.md and check the items with `State: Valid`. If the document does not exist, make it with the title (`# Facts list`), one purpose paragraph, and links to the rule and the document index, and link it from knowledge/index.md.
2. Gather candidates. When finishing a task, they are the decisions of that task record; if the user stated a preference, it is that preference.
3. Pick each candidate by the test of 4.15. Add only what is still valid, affects other tasks after that task, and is not written in rule or design documents. If it belongs in a rule or design document, fix that document and do not add it as an item.
4. Hold the picked candidates against the valid items.
   - If the same content is already there, do not add it.
   - If it changes or reverses a valid item, add a new item and change the old item to Replaced with `{{projinit}} fact replace <old S ID> <kind> <content> --basis <ID>…`. Do not change the other lines of the old item.
   - If it is new, add it with `{{projinit}} fact add <kind> <content> --basis <ID>…`. If you cannot use the command, add it by hand with the next number as 6.11 says.
5. In `Basis`, write the event ID (`E<n>`) or task ID the decision or preference came from. A preference must have an event ID, so if that event is not written yet, write it first with the event record steps (events skill).
6. Run the batch check of the verification tools and make it pass, and tell the user the added or replaced items, one line each. If there was nothing to add, say so. If you are finishing a task, write the same in one line in Progress of that task record.

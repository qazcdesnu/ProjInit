---
name: events
description: Writes user requests and decisions, Assigned, Report, Accepted, Rejected, Raised to user and Told user in the event record of the milestone in progress (knowledge/episodic/Events-M<n>.md). Use when such a thing happens or when the user calls {{call}}events.
---

Write events between the user and the agents in the event record. The rule is "4.14 Event records" of knowledge/procedural/TaskRule.md, and the format is "6.10 Event records".

1. Check whether it is an event to write. Write only User request (a request that changes direction or asks for new work), User decision, Assigned, Report, Accepted, Rejected, Raised to user (needs an answer) and Told user (tells what the lead decided). Do not write simple approvals such as "go ahead" or "OK".
2. Write it with `{{projinit}} event add <kind> <summary> --task <task ID>`. Write the summary in one or two sentences, and do not copy the user's words. The command picks the event record of the milestone in progress (making it and linking it from the index if missing) and the next number, and tells the event ID it made.
   - Unless it is `User request` or `User decision`, give `--by <who> --to <to whom>`. For a reject, give `--criterion <reject reason> --fix <what to fix>`.
   - Do not change an event already written. Write a correction as a new event.
   - If you cannot use the command, write it by hand as 4.14 and 6.10 of TaskRule.md say. The number is the next number across all event records (knowledge/episodic/Events-M*.md).
3. For a user decision, also write it in Decisions of the ongoing record with `{{projinit}} task decide <task ID> <decision> --event E<n>`. If it is a decision or preference to use again after the task, add it with the facts list steps (facts skill).
4. Run the batch check of the verification tools and make it pass.

---
name: feedback
description: Turns a repeated signal pointing at a problem of ProjInit itself into a feedback report, and sends it to the ProjInit repository after the user has seen the whole text and approved it. Use when the hook tells of a feedback draft, when the feedback mode is batch and a PR unit has ended, or when the user calls {{call}}feedback.
---

Polish a feedback draft and send it with the user's approval. The rule is "4.17 Feedback" of knowledge/procedural/TaskRule.md.

1. See the drafts and draft candidates with `{{projinit}} feedback list`. For a candidate with no draft, make one with `{{projinit}} feedback draft --signal <key>`. If the mode is `off`, do nothing.
2. Read the whole text to send with `{{projinit}} feedback show F<n>`.
3. Fill in `symptom`, `reproduce`, `expected` and `proposal` (and `title` and `evidence` if needed) with `printf '%s' "<text>" | {{projinit}} feedback edit F<n> --field <field>`. Do not put in project code, `private/` content, people's names and emails, or secrets, and make domain details general. Do not edit the draft file in the git folder directly.
4. Fix the flagged fields until `{{projinit}} feedback check F<n>` passes. This check looks only at emails, key-shaped strings, absolute paths, and project and repository names. It cannot catch project-specific words (product, customer, domain names) in the problem sentence put into the skeleton's `evidence` or in the first line of events, so make those general yourself.
5. Show the user the whole output of `show` as it is and ask whether to send it. The user may change it, cut parts, or not send it. Do not send without approval.
6. Once approved, run `{{projinit}} feedback send F<n>`. If an issue that looks like the same problem comes up, ask the user and send again with `--comment <number>` or `--new`. If `gh` is missing, give the user the printed link and let them submit it themselves. If it is not to be sent, run `{{projinit}} feedback discard F<n>`.
7. Keep what was sent and what was not in the event record as `User decision` (`events` skill).

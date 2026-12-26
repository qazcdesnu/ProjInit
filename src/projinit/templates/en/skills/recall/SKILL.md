---
name: recall
description: Finds past decisions (facts list), events and task records with memory search and reads the original text. Use when starting a task, when a past decision is needed, when checking whether a report conflicts with an earlier decision, or when the user calls {{call}}recall.
---

Find past decisions and events and read the original text. The rule is "4.1 Start" of knowledge/procedural/TaskRule.md, and the command is "17. Memory search" of knowledge/procedural/VerificationTools.md.

1. If knowledge/semantic/Facts.md exists, read every item with `State: Valid`. Those are the decisions and preferences valid now.
2. Pick 2 to 4 words to search for. Choose words that appear as they are in the records, such as task IDs, feature names and file names.
3. Search with `{{projinit}} memory search "<words>"`. Add `--kind semantic` if you need only decisions, and `--kind episodic` for what happened. Add `--all` to also see decisions from before they changed.
4. If what you want is not there, search again with other words of the same meaning (for example cost and paid, reject and refuse) or shorter words. The search finds words that start with the query word, but not other words of the same meaning or other forms of a verb (`ran` and `run`).
5. Open the `<file>:<line>` in the results and read the original text. Do not judge from one line of the search results.
6. Check. If a decision you found is `Replaced`, read the item that replaced it and use that. If a design or rule document seems to disagree with a valid decision, do not fix it; tell the user.
7. When you use what you found, quote it by ID (`S<n>`, `E<n>`, task ID) and document link. If what you are about to do disagrees with a valid decision, do not go ahead; tell the user, or, as the lead, reject with a decision conflict.

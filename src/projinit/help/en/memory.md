# Memory

Past decisions, events and task records all stay in the repository's documents and are found by search.

## When to use

- Use it to find "why did we decide that?" or "who assigned what?".
- The agent searches on its own with the `recall` skill when it starts a task. You need not ask.

| Record | What it holds | Where |
| --- | --- | --- |
| Facts list | Facts, decisions and preferences used again after a task (`S<n>`). See what is valid now in one place | `knowledge/semantic/Facts.md` |
| Event record | Who asked whom for what, and what was decided (`E<n>`) | `knowledge/episodic/Events-M<n>.md` |
| Ongoing record, done record | What was done in a task, decisions, changed files, verification | `knowledge/episodic/Ongoing.md`, `Done.md` |
| Roadmap, issues | Things to do and their state | `knowledge/prospective/` |

## How to use

- Command: `<projinit> memory search "<query>"`
- Command: add `--kind semantic` to search only facts, decisions and designs, or `--kind episodic` to search only events and task records. `--limit <number>` sets the number of results, and `--all` includes replaced facts.
- Say: "Find why we decided the payment API that way" (`/recall`)
- Say: "Keep doing this from now on", and the agent adds it as a preference (`/facts`).

## More

- Search finds, for each word, words that start with it. `index` also finds `indexes`. It does not find other words with the same meaning.
- Nothing to install. Every search reads the documents directly.
- The agent writes records with the record commands: `<projinit> task` (tasks), `issue` (issues), `event` (events), `fact` (facts and decisions). The commands set the numbers and the format. Events follow the steps of the `events` skill, and facts and decisions those of the `facts` skill.
- When a fact changes, the old item is not deleted. A new item is added and the old one is left as `Replaced`.
- Committed record lines are not changed or deleted.

The rules are in sections 4.14 and 4.15 of the task management rules (`knowledge/procedural/TaskRule.md`).

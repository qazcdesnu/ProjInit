# Document index

This is the way into every document of the project. Before you start work, find and read here the documents that work needs.

Every document must be reachable from this index by following links. When you add a document, always link it from this index (or from a parent document reachable from the index). The detailed rules are in the [documentation rules](procedural/DocumentationRule.md).

Documents sit in four folders by the kind of memory they hold. `procedural/` is how to work (rules), `semantic/` is what is true (product vision, architecture, design), `episodic/` is what happened (task records), and `prospective/` is what to do next (roadmap, issues) ([document location](procedural/DocumentationRule.md#21-document-location)).

## Documents to read by task

### Understanding the product

Read these to understand what this project makes and how it is built. Documents that do not exist yet are made with the user in the first session and linked here.

| Document | Description |
| --- | --- |
| Product vision (`semantic/ProductVision.md`, not yet) | Purpose, key requirements, scope |
| Architecture (`semantic/Architecture.md`, not yet) | Folder layout, languages and style, how to test |
| [README](../README.md "optional") | What the repository is and how to install and run it. It may be absent; if present, update it when the usage changes. |
| [Reference list](semantic/Reference.md "optional") | The material in `reference/` and what it is for. Look for related material when you start a task. |
| [Legacy list](semantic/Legacy.md "optional") | The legacy projects in `legacy/`. Read it to check old behavior or decisions. |

### Task management

Read these when you start or finish a task, plan work, register an issue, commit or open a PR. Every task starts from an ID in the [roadmap](prospective/Roadmap.md) or the [issues](prospective/Issue.md).

| Document | Description |
| --- | --- |
| [Task management rules](procedural/TaskRule.md) | Task IDs (M-T, I, H), state marks (`[ ]`, `[~]`, `[x]`), task flow, record format |
| [Roadmap](prospective/Roadmap.md) | The to-do list and states by milestone (one line each) |
| [Ongoing](episodic/Ongoing.md) | The details of tasks in progress |
| [Done](episodic/Done.md) | The detailed records of finished tasks |
| [Issues](prospective/Issue.md) | Problems found during work, user requests apart from the plan |
| [Review queue](prospective/ReviewQueue.md "optional") | Decisions whose user review was deferred. Made when a decision is deferred. |
| [Autonomous run log](episodic/AutonomousRunLog.md "optional") | The scope and state when given a range longer than one task. Made when needed. |
| [blackboard](episodic/Board.md "optional") | The working memory of the lead and worker team. Only the lead writes, changes and deletes it. Made when the team is turned on. |
| [Facts list](semantic/Facts.md "optional") | Facts, decisions and preferences true now and used again after a task. Read the valid items when you start a task. |
| Event record (`episodic/Events-M<n>.md`) | For each milestone, the events between the user and the agents while it is in progress. Link each one here when it is made. |
| [Team rules](procedural/TeamRule.md) | The setup, scopes, report and evaluation formats, accepting and rejecting, and commits when the lead, worker and evaluator team is on |
| [Commit rules](procedural/CommitRule.md) | Commit unit, timing and message format by task ID, the `commit-msg` hook |
| [PR rules](procedural/PullRequestRule.md) | Stacked task branches, push after commit, PR title and body, merge commits in number order, CI |

### Detailed design

Read these before you build a component. The detailed design document of each component goes in `knowledge/semantic/design/`.

| Document | Description | Related tasks |
| --- | --- | --- |
| _(not yet)_ | Link a detailed design document here when you make it. | |

### Documentation work

Read these when you make or change a document.

| Document | Description |
| --- | --- |
| [Documentation rules](procedural/DocumentationRule.md) | Document format, link and anchor rules, no orphan documents, documents-first principle |
| [Pointer conventions](procedural/Traceability.md) | The format for code pointers in documents |
| [Material folder rules](procedural/MaterialRule.md) | Reference material `reference/`, legacy projects `legacy/`, local material `private/`, list documents |
| [Verification tools](procedural/VerificationTools.md) | How to run the link, orphan document and pointer checks |

### Code work

Read these when you write or change code. Before code work, always check the documents-first principle in the [documentation rules](procedural/DocumentationRule.md) first.

| Document | Description |
| --- | --- |
| [Code rules](procedural/CodeRule.md) | Documents-first steps, folder layout, style, tests, done criteria |
| [Pointer conventions](procedural/Traceability.md) | Two-way pointers between documents and code (syntax tree symbol pointers, `@doc:` pointers, symbol rules by language) |
| [Verification tools](procedural/VerificationTools.md) | What the checkers check, how to run them, automatic runs, settings |

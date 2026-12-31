# Code rules

This document holds the rules for all code work in the project. Its purpose is to keep code development consistent and sustainable. The full list of documents is in the [document index](../index.md).

## 1. Documents-first steps

All code work follows the order below. Do not change the order.

1. Find and read the documents related to the work in the [document index](../index.md).
2. Pick the task ID and start the task. It must be a task in the [roadmap](../prospective/Roadmap.md) or an [issue](../prospective/Issue.md); if there is none, register it first. The state change and the [Ongoing](../episodic/Ongoing.md) record follow the [task management rules](TaskRule.md#41-start).
3. If the documents that define the work are missing or not enough, write or change the documents first as the [documentation rules](DocumentationRule.md) say.
   - The detailed design document (`knowledge/semantic/design/`) names the modules, classes and functions to build and their behavior. Write symbols that are not in the code yet as inline code. Do not make code pointer links to symbols that are not in the code.
4. Make stubs of the symbols to build ([pointer conventions](Traceability.md#8-stub-marks)). A stub has only the symbol's definition (name and signature), a pointer to its basis document and the stub mark `@stub: <task ID>`; its body is empty or the language's "not implemented" idiom. For the symbols that now have stubs, change the inline code in the document to code pointer links. At this step all checks pass, so the ongoing record can be committed. Code work is in progress only once the stubs exist.
5. Build the stubs as the document says, and remove the `@stub:` mark from each symbol that is fully built. The `@stub:` marks left are the list of "what the documents require but is not built yet". New symbols you need are made in the same order from step 4.
6. Run all of the [verification tools](VerificationTools.md) and pass them. The task cannot finish while `@stub:` marks are left.
7. Finish the task as the [task management rules](TaskRule.md#43-finishing) say.

Do not change code first and then fit the documents to the code. If while building you decide a way different from the document is needed, stop writing code and fix the document first.

## 2. Folder layout

The paths common to every project are below. Other folders (product code, tests, build settings and so on) are set by the project's **architecture** document. The architecture document is in the product section of the [document index](../index.md).

| Path | Use |
| --- | --- |
| `AGENTS.md` | The entry document ([documentation rules](DocumentationRule.md#7-entry-document)). |
| `CLAUDE.md` | The file that imports `AGENTS.md` when Claude Code is used (`@AGENTS.md`). |
| `knowledge/` | All documents (the knowledge store). The rules for code work ([document location](DocumentationRule.md#21-document-location)). |
| `projinit.toml` | Checker settings ([settings in the verification tools](VerificationTools.md#11-settings)). |
| `.claude/` | Only when Claude Code is used. Holds the hooks that run the checkers automatically ([verification tools](VerificationTools.md#9-batch-and-automatic-runs)) and the [procedure skills](TaskRule.md#416-procedure-skills). |
| `.codex/`, `.agents/` | Only when Codex is used. `.codex/` holds the hooks, and `.agents/skills/` holds the procedure skills. |
| `.githooks/` | The git hooks kept in the repository: `pre-commit` and `commit-msg` ([commit rules](CommitRule.md#5-enforcement)). |
| `.github/` | The PR template and CI ([PR rules](PullRequestRule.md)). |

If a new top-level folder is needed, first change the folder table of the architecture document.

## 3. Language and style

The programming language, the tools for it (version management, dependency management, how to run) and naming and formatting are set by the architecture document. Whatever the language, keep to these.

- A function does one thing. If the same logic shows up in two or more places, move it to a shared module.
- Do not leave unused code or commented-out code.
- Comments say "why", not "what". The description of behavior belongs in the documents.

## 4. Document-code traceability

Documents and code are linked with two-way pointers. The format and rules follow the [pointer conventions](Traceability.md). In short:

- Documents point at a specific symbol in the code (a syntax tree unit) with a markdown link. The language does not have to be Python.
- Code points at its basis document with a docstring or a comment.
- Every module and every public top-level class and function must point at its basis document.
- A pointer in only one direction is not allowed.

## 5. Tests

- The location, naming, framework and commands of the tests are set by the architecture document. Write the commands as project commands in the [settings in the verification tools](VerificationTools.md#11-settings) so the batch check runs them too.
- For each public behavior the documents define, test at least one normal case and one failure case.
- Tests are code too, so the [pointer conventions](Traceability.md) apply the same way. A test module points at the document that defines the behavior it checks.
- When you fix a bug, first add a test that reproduces it, and check that it fails before the fix.

### 5.1 Test kinds

Tests are split into three kinds by what they run and how widely. Keep only the kinds the project needs.

| Kind | What it runs | Example |
| --- | --- | --- |
| Unit | One function, class or module. Other parts and outside resources are stood in for or made temporarily. | Give one parsing function an input and check the result. |
| Integration | Several modules, or real outside resources (file system, git, database, network server) together | The storage layer writes to and reads from a real database. |
| End-to-end | The whole thing, the way the user uses it (commands, screens, API) | Run a command and check the result files and output. |

- Which kind to test with follows the level of the document that defines the behavior. Function behavior in a design document is checked with unit tests, promises between components with integration tests, and usage flows in the product vision with end-to-end tests.

### 5.2 Placement

- Each kind gets its own folder under the top test folder (for example `tests/unit/`, `tests/integration/`, `tests/e2e/`). Inside, follow the code structure. A unit test for `parser/lexer` in the code root goes under `parser/` in the unit folder. This is so a test can be found from the code location.
- Test helpers shared across kinds (temporary repositories, fixed data and so on) go in the top test folder or a shared folder under it.
- If the language or framework has a convention for where tests go, follow it (for example Rust unit tests in `mod tests` of the same file, Go in `_test.go` of the same package). Even then, keep the kinds apart by name or folder.
- Write the real folder names, file naming rules and commands for each kind in the architecture document.

### 5.3 Running

- Put every kind in the project commands of the batch check, so they run whenever work is finished.
- The batch check runs every time the agent ends a turn ([verification tools](VerificationTools.md#9-batch-and-automatic-runs)). So tests must be fast. Give a command that depends only on some paths its `paths`, so it runs only when they change. If a slow kind appears, first look for ways to make it fast (shared setup, parallel runs). If it is still hard to run every time, decide to run that kind only in CI and write that decision in the architecture document.

## 6. Verification and done criteria

Code work counts as done only when the batch check `<projinit> check` of the [verification tools](VerificationTools.md#1-how-to-run) succeeds (exit code 0). This command runs every checker and the project commands (tests and so on).

This check runs automatically through the Stop hook and pre-commit ([verification tools](VerificationTools.md#9-batch-and-automatic-runs)). Do not rely on the automatic runs; run it yourself before finishing work.

Do not finish work with verification failing. If you cannot solve a failure, report the failure as it is.

## 7. Changes and maintenance

- To change behavior, first fix the document that defines it. Then fix the code.
- If you change a symbol's name or place, the [pointer checker](VerificationTools.md#4-pointer-checker) shows the broken pointers. Fix the pointers in the documents to the new name first, then change the code.
- If pointers disagree, fix the document → code pointers first, as the [priority in the pointer conventions](Traceability.md#9-priority-when-they-disagree) says, and then fix the code → document pointers from that.
- If you delete a symbol, also delete or fix the document content that pointed at it.
